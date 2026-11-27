"""
api/services/db_service.py
Servicio de acceso a PostgreSQL para métricas, derivaciones y healthcheck.
Incluye fallback seguro en memoria si PostgreSQL no está disponible (ej. tests locales).
"""

import logging
import os
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://chatphone:chatphone_secret@postgres:5432/chatphone_db",
)


class DBService:
    """Capa de acceso a datos PostgreSQL."""

    def __init__(self, dsn: Optional[str] = None):
        self.dsn = dsn or DATABASE_URL
        # Buffer en memoria para fallback cuando no hay DB o worker activo
        self._memory_interactions: list[dict] = []
        self._memory_escalations: list[dict] = []

    def _get_conn(self):
        import psycopg2

        return psycopg2.connect(self.dsn, connect_timeout=2)

    def check_health(self) -> dict:
        try:
            conn = self._get_conn()
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
            conn.close()
            return {"status": "ok"}
        except Exception as exc:
            return {"status": "unavailable", "detail": str(exc)}

    def record_local_fallback(self, interaction: dict, escalation: Optional[dict] = None):
        """Guarda en memoria en caso de que la cola o Postgres no estén activos."""
        self._memory_interactions.append(interaction)
        if len(self._memory_interactions) > 1000:
            self._memory_interactions = self._memory_interactions[-1000:]

        if escalation:
            self._memory_escalations.append(escalation)
            if len(self._memory_escalations) > 500:
                self._memory_escalations = self._memory_escalations[-500:]

    def get_metrics_summary(self) -> dict:
        """Retorna KPIs agregados para el dashboard."""
        try:
            conn = self._get_conn()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        COUNT(*) AS total,
                        COALESCE(AVG(latencia_ms), 0) AS avg_latency,
                        COALESCE(PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY latencia_ms), 0) AS p95_latency,
                        COUNT(*) FILTER (WHERE ruta_tomada IN ('RAG_FAQ', 'CONSULTA_SIEBEL')) AS automatizadas,
                        COUNT(*) FILTER (WHERE ruta_tomada IN ('DERIVACION_HUMANA', 'BAJA_URGENTE', 'FALLBACK_SIEBEL')) AS derivadas
                    FROM interacciones;
                    """
                )
                row = cur.fetchone()

                cur.execute(
                    "SELECT canal, COUNT(*) FROM interacciones GROUP BY canal;"
                )
                by_channel = {r[0]: r[1] for r in cur.fetchall()}

                cur.execute(
                    "SELECT ruta_tomada, COUNT(*) FROM interacciones GROUP BY ruta_tomada;"
                )
                by_route = {r[0]: r[1] for r in cur.fetchall()}

            conn.close()

            total = int(row[0] or 0)
            automatizadas = int(row[3] or 0)
            derivadas = int(row[4] or 0)
            contencion_pct = round((automatizadas / total * 100), 2) if total > 0 else 0.0
            derivacion_pct = round((derivadas / total * 100), 2) if total > 0 else 0.0

            return {
                "source": "postgresql",
                "total_interacciones": total,
                "automatizadas": automatizadas,
                "derivadas": derivadas,
                "tasa_contencion_pct": contencion_pct,
                "tasa_derivacion_pct": derivacion_pct,
                "latencia_promedio_ms": round(float(row[1] or 0), 1),
                "latencia_p95_ms": round(float(row[2] or 0), 1),
                "distribucion_canal": by_channel,
                "distribucion_ruta": by_route,
            }
        except Exception as exc:
            logger.debug(f"Usando métricas en memoria (PostgreSQL no disponible): {exc}")
            return self._get_memory_metrics()

    def _get_memory_metrics(self) -> dict:
        total = len(self._memory_interactions)
        auto_routes = {"RAG_FAQ", "CONSULTA_SIEBEL"}
        automatizadas = sum(1 for i in self._memory_interactions if i.get("ruta_tomada") in auto_routes)
        derivadas = total - automatizadas

        latencies = sorted(i.get("latencia_ms", 0) for i in self._memory_interactions)
        avg_lat = round(sum(latencies) / total, 1) if total > 0 else 0.0
        p95_idx = int(0.95 * (total - 1)) if total > 0 else 0
        p95_lat = float(latencies[p95_idx]) if total > 0 else 0.0

        by_channel: dict[str, int] = {}
        by_route: dict[str, int] = {}
        for item in self._memory_interactions:
            c = item.get("canal", "web")
            r = item.get("ruta_tomada", "UNKNOWN")
            by_channel[c] = by_channel.get(c, 0) + 1
            by_route[r] = by_route.get(r, 0) + 1

        return {
            "source": "memory_fallback",
            "total_interacciones": total,
            "automatizadas": automatizadas,
            "derivadas": derivadas,
            "tasa_contencion_pct": round((automatizadas / total * 100), 2) if total > 0 else 0.0,
            "tasa_derivacion_pct": round((derivadas / total * 100), 2) if total > 0 else 0.0,
            "latencia_promedio_ms": avg_lat,
            "latencia_p95_ms": p95_lat,
            "distribucion_canal": by_channel,
            "distribucion_ruta": by_route,
        }

    def get_escalations(self, limit: int = 50) -> list[dict]:
        """Retorna las últimas derivaciones registradas."""
        try:
            conn = self._get_conn()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, interaction_id, cliente_id, motivo, prioridad, estado, created_at
                    FROM derivaciones
                    ORDER BY created_at DESC
                    LIMIT %s;
                    """,
                    (limit,),
                )
                rows = cur.fetchall()
            conn.close()
            return [
                {
                    "id": r[0],
                    "interaction_id": r[1],
                    "cliente_id": r[2],
                    "motivo": r[3],
                    "prioridad": r[4],
                    "estado": r[5],
                    "created_at": r[6].isoformat() if isinstance(r[6], datetime) else str(r[6]),
                }
                for r in rows
            ]
        except Exception as exc:
            logger.debug(f"Usando derivaciones en memoria: {exc}")
            return list(reversed(self._memory_escalations[-limit:]))


_db_instance: Optional[DBService] = None


def get_db_service() -> DBService:
    global _db_instance
    if _db_instance is None:
        _db_instance = DBService()
    return _db_instance
