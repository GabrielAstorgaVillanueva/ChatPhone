"""Cliente para publicar eventos de métricas y derivaciones en RabbitMQ o Amazon SQS."""

import json
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

QUEUE_BACKEND = os.getenv("QUEUE_BACKEND", "rabbitmq").lower()
METRICS_QUEUE = "q-chatphone-metrics"
ESCALATIONS_QUEUE = "q-chatphone-escalations"


class QueueClient:
    """Publicador de eventos asíncronos hacia RabbitMQ o Amazon SQS."""

    def __init__(self, backend: Optional[str] = None):
        self.backend = (backend or QUEUE_BACKEND).lower()
        self.rabbitmq_host = os.getenv("RABBITMQ_HOST", "rabbitmq")
        self.rabbitmq_port = int(os.getenv("RABBITMQ_PORT", "5672"))
        self.rabbitmq_user = os.getenv("RABBITMQ_USER", "guest")
        self.rabbitmq_password = os.getenv("RABBITMQ_PASSWORD", "guest")

        self.aws_region = os.getenv("AWS_REGION", "us-east-1")
        self.sqs_urls = {
            METRICS_QUEUE: os.getenv("SQS_METRICS_QUEUE_URL", ""),
            ESCALATIONS_QUEUE: os.getenv("SQS_ESCALATIONS_QUEUE_URL", ""),
        }

    def publish(self, queue_name: str, payload: dict) -> bool:
        """Publica un mensaje JSON en la cola indicada."""
        message_body = json.dumps(payload, ensure_ascii=False, default=str)

        if self.backend == "sqs":
            return self._publish_sqs(queue_name, message_body)
        return self._publish_rabbitmq(queue_name, message_body)

    def publish_metric(self, payload: dict) -> bool:
        """Envía evento de interacción a q-chatphone-metrics."""
        return self.publish(METRICS_QUEUE, payload)

    def publish_escalation(self, payload: dict) -> bool:
        """Envía evento de derivación humana a q-chatphone-escalations."""
        return self.publish(ESCALATIONS_QUEUE, payload)

    def _publish_rabbitmq(self, queue_name: str, body: str) -> bool:
        try:
            import pika

            credentials = pika.PlainCredentials(
                self.rabbitmq_user, self.rabbitmq_password
            )
            params = pika.ConnectionParameters(
                host=self.rabbitmq_host,
                port=self.rabbitmq_port,
                credentials=credentials,
                connection_attempts=2,
                retry_delay=0.5,
                socket_timeout=1.5,
            )
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue=queue_name, durable=True)
            channel.basic_publish(
                exchange="",
                routing_key=queue_name,
                body=body.encode("utf-8"),
                properties=pika.BasicProperties(delivery_mode=2),
            )
            connection.close()
            return True
        except Exception as exc:
            logger.warning(f"No se pudo publicar en RabbitMQ ({queue_name}): {exc}")
            return False

    def _publish_sqs(self, queue_name: str, body: str) -> bool:
        try:
            import boto3

            queue_url = self.sqs_urls.get(queue_name)
            if not queue_url:
                logger.warning(f"URL SQS no configurada para {queue_name}")
                return False

            sqs = boto3.client("sqs", region_name=self.aws_region)
            sqs.send_message(QueueUrl=queue_url, MessageBody=body)
            return True
        except Exception as exc:
            logger.warning(f"No se pudo publicar en SQS ({queue_name}): {exc}")
            return False

    def check_health(self) -> dict:
        """Verifica conectividad con el broker configurado."""
        if self.backend == "sqs":
            try:
                import boto3

                sqs = boto3.client("sqs", region_name=self.aws_region)
                url = self.sqs_urls.get(METRICS_QUEUE)
                if url:
                    sqs.get_queue_attributes(QueueUrl=url, AttributeNames=["QueueArn"])
                    return {"status": "ok", "backend": "sqs"}
                return {"status": "unconfigured", "backend": "sqs"}
            except Exception as exc:
                return {"status": "error", "backend": "sqs", "detail": str(exc)}

        try:
            import pika

            credentials = pika.PlainCredentials(
                self.rabbitmq_user, self.rabbitmq_password
            )
            params = pika.ConnectionParameters(
                host=self.rabbitmq_host,
                port=self.rabbitmq_port,
                credentials=credentials,
                connection_attempts=1,
                socket_timeout=1.0,
            )
            conn = pika.BlockingConnection(params)
            conn.close()
            return {"status": "ok", "backend": "rabbitmq"}
        except Exception as exc:
            return {"status": "unavailable", "backend": "rabbitmq", "detail": str(exc)}


_queue_instance: Optional[QueueClient] = None


def get_queue_client() -> QueueClient:
    global _queue_instance
    if _queue_instance is None:
        _queue_instance = QueueClient()
    return _queue_instance
