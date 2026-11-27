"""
workers/main_worker.py
Workers asíncronos para consumir eventos de q-chatphone-metrics y
q-chatphone-escalations e insertarlos en PostgreSQL.

Soporta dualidad QUEUE_BACKEND=rabbitmq | sqs.
"""

import json
import logging
import os
import signal
import sys
import time

import psycopg2

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [WORKER] %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://chatphone:chatphone_secret@postgres:5432/chatphone_db",
)
QUEUE_BACKEND = os.getenv("QUEUE_BACKEND", "rabbitmq").lower()
METRICS_QUEUE = "q-chatphone-metrics"
ESCALATIONS_QUEUE = "q-chatphone-escalations"

RUNNING = True


def _handle_signal(signum, frame):
    global RUNNING
    logger.info("Señal de apagado recibida, cerrando worker...")
    RUNNING = False


signal.signal(signal.SIGINT, _handle_signal)
signal.signal(signal.SIGTERM, _handle_signal)


def ensure_schema(conn):
    """Asegura que las tablas existan incluso si el volumen pgdata ya estaba creado."""
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS interacciones (
                id VARCHAR(64) PRIMARY KEY,
                cliente_id VARCHAR(32) NOT NULL,
                canal VARCHAR(16) NOT NULL,
                mensaje_original TEXT NOT NULL,
                mensaje_anonimizado TEXT NOT NULL,
                ruta_tomada VARCHAR(32) NOT NULL,
                respuesta TEXT NOT NULL,
                latencia_ms INT NOT NULL,
                feedback_score INT DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS derivaciones (
                id SERIAL PRIMARY KEY,
                interaction_id VARCHAR(64) REFERENCES interacciones(id),
                cliente_id VARCHAR(32) NOT NULL,
                motivo VARCHAR(64) NOT NULL,
                prioridad VARCHAR(16) DEFAULT 'ALTA',
                estado VARCHAR(16) DEFAULT 'PENDIENTE',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def get_db_connection():
    while RUNNING:
        try:
            conn = psycopg2.connect(DATABASE_URL)
            conn.autocommit = True
            ensure_schema(conn)
            return conn
        except Exception as exc:
            logger.warning(f"Esperando PostgreSQL: {exc}")
            time.sleep(3)
    return None


def insert_interaction(conn, data: dict):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO interacciones (
                id, cliente_id, canal, mensaje_original,
                mensaje_anonimizado, ruta_tomada, respuesta,
                latencia_ms, feedback_score
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING;
            """,
            (
                data.get("id"),
                data.get("cliente_id", "anon"),
                data.get("canal", "web"),
                data.get("mensaje_original", ""),
                data.get("mensaje_anonimizado", ""),
                data.get("ruta_tomada", "UNKNOWN"),
                data.get("respuesta", ""),
                int(data.get("latencia_ms", 0)),
                data.get("feedback_score"),
            ),
        )


def insert_escalation(conn, data: dict):
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO derivaciones (
                interaction_id, cliente_id, motivo, prioridad, estado
            )
            VALUES (%s, %s, %s, %s, %s);
            """,
            (
                data.get("interaction_id"),
                data.get("cliente_id", "anon"),
                data.get("motivo", "Derivación automática"),
                data.get("prioridad", "ALTA"),
                data.get("estado", "PENDIENTE"),
            ),
        )


def run_rabbitmq_worker(conn):
    import pika

    host = os.getenv("RABBITMQ_HOST", "rabbitmq")
    port = int(os.getenv("RABBITMQ_PORT", "5672"))
    user = os.getenv("RABBITMQ_USER", "guest")
    password = os.getenv("RABBITMQ_PASSWORD", "guest")

    while RUNNING:
        try:
            credentials = pika.PlainCredentials(user, password)
            params = pika.ConnectionParameters(
                host=host,
                port=port,
                credentials=credentials,
                heartbeat=60,
            )
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue=METRICS_QUEUE, durable=True)
            channel.queue_declare(queue=ESCALATIONS_QUEUE, durable=True)

            def on_metric(ch, method, properties, body):
                try:
                    payload = json.loads(body.decode("utf-8"))
                    insert_interaction(conn, payload)
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                    logger.info(f"Interacción persistida: {payload.get('id')}")
                except Exception as exc:
                    logger.error(f"Error procesando métrica: {exc}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

            def on_escalation(ch, method, properties, body):
                try:
                    payload = json.loads(body.decode("utf-8"))
                    insert_escalation(conn, payload)
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                    logger.info(f"Derivación persistida para cliente: {payload.get('cliente_id')}")
                except Exception as exc:
                    logger.error(f"Error procesando derivación: {exc}")
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

            channel.basic_qos(prefetch_count=10)
            channel.basic_consume(queue=METRICS_QUEUE, on_message_callback=on_metric)
            channel.basic_consume(queue=ESCALATIONS_QUEUE, on_message_callback=on_escalation)

            logger.info("Worker RabbitMQ escuchando colas...")
            while RUNNING:
                connection.process_data_events(time_limit=1)

            connection.close()
        except Exception as exc:
            logger.warning(f"Reconectando a RabbitMQ en 3s: {exc}")
            time.sleep(3)


def run_sqs_worker(conn):
    import boto3

    region = os.getenv("AWS_REGION", "us-east-1")
    metrics_url = os.getenv("SQS_METRICS_QUEUE_URL", "")
    escalations_url = os.getenv("SQS_ESCALATIONS_QUEUE_URL", "")

    sqs = boto3.client("sqs", region_name=region)
    logger.info("Worker SQS iniciado...")

    while RUNNING:
        for url, handler in [
            (metrics_url, insert_interaction),
            (escalations_url, insert_escalation),
        ]:
            if not url:
                continue
            try:
                resp = sqs.receive_message(
                    QueueUrl=url,
                    MaxNumberOfMessages=10,
                    WaitTimeSeconds=5,
                )
                for msg in resp.get("Messages", []):
                    payload = json.loads(msg["Body"])
                    handler(conn, payload)
                    sqs.delete_message(
                        QueueUrl=url, ReceiptHandle=msg["ReceiptHandle"]
                    )
            except Exception as exc:
                logger.error(f"Error leyendo SQS: {exc}")
                time.sleep(2)


def main():
    logger.info(f"Iniciando Chat-Phone Worker (backend={QUEUE_BACKEND})")
    conn = get_db_connection()
    if conn is None:
        sys.exit(0)

    if QUEUE_BACKEND == "sqs":
        run_sqs_worker(conn)
    else:
        run_rabbitmq_worker(conn)


if __name__ == "__main__":
    main()
