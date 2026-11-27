"""
tests/locustfile.py
Pruebas de carga con Locust para medir throughput y latencia p50, p95, p99.

Uso:
  locust -f tests/locustfile.py --host=http://localhost:8000 --headless -u 20 -r 5 -t 30s
"""

import os
import random
from locust import HttpUser, between, task

API_KEY = os.getenv("API_KEY", "chatphone-api-key-2024")

SAMPLE_QUERIES = [
    ("12345", "web", "Se me cayó la fibra óptica y tengo luz roja LOS"),
    ("67890", "whatsapp", "¿Cuándo vence mi boleta de este mes?"),
    ("12345", "app", "¿Cuál es el estado de mi reclamo número 88421?"),
    ("55555", "web", "¿Cómo cambio la clave del Wi-Fi?"),
    ("44444", "web", "Quiero saber de los planes de internet hogar"),
    ("33333", "whatsapp", "Voy a poner un reclamo en SERNAC"),
    ("22222", "app", "Quiero dar de baja mi plan ahora mismo"),
    ("11111", "web", "Mi RUT es 12.345.678-9 y necesito convenio de pago"),
]


class ChatPhoneUser(HttpUser):
    wait_time = between(0.5, 2.0)

    @task(5)
    def send_chat(self):
        cliente_id, canal, mensaje = random.choice(SAMPLE_QUERIES)
        self.client.post(
            "/api/v1/chat",
            headers={"X-API-Key": API_KEY},
            json={
                "cliente_id": cliente_id,
                "canal": canal,
                "mensaje": mensaje,
            },
            name="/api/v1/chat",
        )

    @task(1)
    def check_health(self):
        self.client.get("/api/v1/health", name="/api/v1/health")

    @task(1)
    def check_metrics(self):
        self.client.get("/api/v1/metrics/summary", name="/api/v1/metrics/summary")
