"""Cliente HTTP hacia Siebel Mock con Circuit Breaker, timeout y reintentos."""

import logging
import os
import time
from enum import Enum
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

SIEBEL_BASE_URL = os.getenv("SIEBEL_BASE_URL", "http://siebel-mock:8001")
SIEBEL_TIMEOUT = float(os.getenv("SIEBEL_TIMEOUT", "1.5"))
SIEBEL_MAX_RETRIES = int(os.getenv("SIEBEL_MAX_RETRIES", "2"))


class CircuitState(str, Enum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF-OPEN"


class CircuitBreaker:
    """Implementación del patrón Circuit Breaker para llamadas a Siebel."""

    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: Optional[float] = None

    def allow_request(self) -> bool:
        """Determina si se permite ejecutar la llamada."""
        if self.state == CircuitState.CLOSED:
            return True

        if self.state == CircuitState.OPEN:
            elapsed = time.time() - (self.last_failure_time or 0)
            if elapsed >= self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                logger.info("Circuit Breaker pasó a estado HALF-OPEN")
                return True
            return False

        # HALF-OPEN: permitir llamada de prueba
        return True

    def record_success(self) -> None:
        """Registra un éxito y cierra el circuito."""
        self.failure_count = 0
        self.last_failure_time = None
        if self.state != CircuitState.CLOSED:
            logger.info("Circuit Breaker recuperado -> CLOSED")
        self.state = CircuitState.CLOSED

    def record_failure(self) -> None:
        """Registra un fallo y abre el circuito si supera el umbral."""
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.state == CircuitState.HALF_OPEN or self.failure_count >= self.failure_threshold:
            if self.state != CircuitState.OPEN:
                logger.warning(
                    f"Circuit Breaker ABIERTO tras {self.failure_count} fallos"
                )
            self.state = CircuitState.OPEN

    def reset(self) -> None:
        """Restablece manualmente el circuito."""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None

    def get_status(self) -> dict:
        return {
            "state": self.state.value,
            "failure_count": self.failure_count,
            "failure_threshold": self.failure_threshold,
            "recovery_timeout_s": self.recovery_timeout,
        }


class SiebelClient:
    """Cliente HTTP hacia Siebel CRM con Circuit Breaker, timeout y reintentos."""

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        failure_threshold: int = 3,
        recovery_timeout: float = 30.0,
    ):
        self.base_url = (base_url or SIEBEL_BASE_URL).rstrip("/")
        self.timeout = timeout if timeout is not None else SIEBEL_TIMEOUT
        self.max_retries = max_retries if max_retries is not None else SIEBEL_MAX_RETRIES
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=failure_threshold,
            recovery_timeout=recovery_timeout,
        )

    async def get_customer_info(self, cliente_id: str) -> dict:
        """
        Consulta información del cliente en Siebel.

        Si el Circuit Breaker está OPEN o fallan todos los reintentos,
        retorna un resultado con `degraded=True` y `escalar_humano=True`.
        """
        start = time.time()

        if not self.circuit_breaker.allow_request():
            latency_ms = int((time.time() - start) * 1000)
            return {
                "ok": False,
                "degraded": True,
                "escalar_humano": True,
                "circuit_state": self.circuit_breaker.state.value,
                "motivo": "Circuit Breaker OPEN: Siebel CRM no disponible, derivación automática a agente humano.",
                "data": None,
                "latencia_ms": latency_ms,
            }

        last_error = ""
        attempts = 1 + self.max_retries  # 1 intento inicial + max_retries

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(1, attempts + 1):
                try:
                    resp = await client.get(
                        f"{self.base_url}/api/v1/clientes/{cliente_id}"
                    )
                    if resp.status_code == 200:
                        self.circuit_breaker.record_success()
                        latency_ms = int((time.time() - start) * 1000)
                        return {
                            "ok": True,
                            "degraded": False,
                            "escalar_humano": False,
                            "circuit_state": self.circuit_breaker.state.value,
                            "data": resp.json(),
                            "intentos": attempt,
                            "latencia_ms": latency_ms,
                        }
                    last_error = f"HTTP {resp.status_code}: {resp.text}"
                except Exception as exc:
                    last_error = f"{type(exc).__name__}: {exc}"

                logger.warning(
                    f"Intento {attempt}/{attempts} a Siebel falló: {last_error}"
                )

        # Todos los reintentos fallaron
        self.circuit_breaker.record_failure()
        latency_ms = int((time.time() - start) * 1000)

        return {
            "ok": False,
            "degraded": True,
            "escalar_humano": True,
            "circuit_state": self.circuit_breaker.state.value,
            "motivo": f"Fallo de conexión con Siebel tras {attempts} intentos ({last_error}). Derivado a agente humano.",
            "data": None,
            "intentos": attempts,
            "latencia_ms": latency_ms,
        }

    async def toggle_remote_fail(
        self, force: Optional[bool] = None, latency_ms: Optional[int] = None
    ) -> dict:
        """Llama al endpoint de control de Siebel Mock para simular/restablecer fallas."""
        params = {}
        if force is not None:
            params["force"] = str(force).lower()
        if latency_ms is not None:
            params["latency_ms"] = latency_ms

        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                resp = await client.post(
                    f"{self.base_url}/admin/toggle-fail", params=params
                )
                resp.raise_for_status()
                data = resp.json()
                # Si se restablece (force_fail=False), resetear el circuit breaker local
                if not data.get("simulator_state", {}).get("force_fail", True):
                    self.circuit_breaker.reset()
                return {
                    "ok": True,
                    "siebel_mock": data,
                    "circuit_breaker": self.circuit_breaker.get_status(),
                }
        except Exception as exc:
            return {
                "ok": False,
                "error": str(exc),
                "circuit_breaker": self.circuit_breaker.get_status(),
            }


_siebel_instance: Optional[SiebelClient] = None


def get_siebel_client() -> SiebelClient:
    """Singleton del cliente Siebel."""
    global _siebel_instance
    if _siebel_instance is None:
        _siebel_instance = SiebelClient()
    return _siebel_instance
