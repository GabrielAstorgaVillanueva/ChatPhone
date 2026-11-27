"""
siebel_mock/main.py
Microservicio Mock del CRM Siebel para Chat-Phone EP3.

Funcionalidad:
  - Simula consultas de cliente, boletas, estado de reclamos y solicitudes.
  - Incluye un interruptor (/admin/toggle-fail y /admin/config) para forzar
    errores HTTP 500 o latencia alta y así demostrar el patrón Circuit Breaker.
"""

import asyncio
import os
import random
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="Siebel CRM Mock API",
    description="Simulador de CRM Siebel para pruebas de resiliencia y Circuit Breaker",
    version="1.0.0",
)

# Estado mutable del simulador de fallas
SIMULATOR_STATE = {
    "force_fail": False,
    "extra_latency_ms": 0,
    "fail_rate": 0.0,
}

# Datos mock por defecto para clientes
MOCK_CUSTOMERS = {
    "12345": {
        "cliente_id": "12345",
        "nombre": "Juan Pérez González",
        "plan": "Fibra 600 + TV Hogar",
        "estado_cuenta": "AL_DIA",
        "deuda_actual": 0,
        "boleta_mes": 34990,
        "fecha_vencimiento": "2026-12-25",
        "reclamos": [
            {"ticket": "REC-88421", "estado": "EN_PROCESO", "motivo": "Intermitencia Wi-Fi"}
        ],
        "portabilidad": {"estado": "COMPLETADA", "fecha": "2025-03-10"},
    },
    "67890": {
        "cliente_id": "67890",
        "nombre": "María Soto Muñoz",
        "plan": "Fibra 300",
        "estado_cuenta": "MOROSO",
        "deuda_actual": 39980,
        "boleta_mes": 19990,
        "fecha_vencimiento": "2026-11-25",
        "reclamos": [],
        "portabilidad": {"estado": "SIN_SOLICITUD", "fecha": None},
    },
}


class FailConfigRequest(BaseModel):
    force_fail: Optional[bool] = None
    extra_latency_ms: Optional[int] = None
    fail_rate: Optional[float] = None


async def _maybe_simulate_failure():
    """Aplica latencia artificial y/o error 500 según la configuración."""
    if SIMULATOR_STATE["extra_latency_ms"] > 0:
        await asyncio.sleep(SIMULATOR_STATE["extra_latency_ms"] / 1000.0)

    if SIMULATOR_STATE["force_fail"]:
        raise HTTPException(
            status_code=500,
            detail="Siebel CRM Internal Error (Simulated Failure)",
        )

    if SIMULATOR_STATE["fail_rate"] > 0 and random.random() < SIMULATOR_STATE["fail_rate"]:
        raise HTTPException(
            status_code=503,
            detail="Siebel CRM Temporarily Unavailable (Random Failure)",
        )


@app.get("/health")
async def health():
    return {
        "status": "ok" if not SIMULATOR_STATE["force_fail"] else "degraded",
        "simulator_state": SIMULATOR_STATE,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/api/v1/clientes/{cliente_id}")
async def get_cliente(cliente_id: str):
    """Retorna la ficha del cliente desde Siebel."""
    await _maybe_simulate_failure()

    if cliente_id in MOCK_CUSTOMERS:
        return MOCK_CUSTOMERS[cliente_id]

    # Generar ficha determinística para cualquier otro cliente_id
    return {
        "cliente_id": cliente_id,
        "nombre": f"Cliente #{cliente_id}",
        "plan": "Fibra 300 Hogar",
        "estado_cuenta": "AL_DIA",
        "deuda_actual": 0,
        "boleta_mes": 19990,
        "fecha_vencimiento": "2026-12-25",
        "reclamos": [
            {"ticket": f"REC-{cliente_id[-4:].zfill(4)}", "estado": "RESUELTO", "motivo": "Consulta facturación"}
        ],
        "portabilidad": {"estado": "SIN_SOLICITUD", "fecha": None},
    }


@app.post("/admin/toggle-fail")
async def toggle_fail(force: Optional[bool] = None, latency_ms: Optional[int] = None):
    """Alterna o establece el modo de falla del Siebel Mock."""
    if force is not None:
        SIMULATOR_STATE["force_fail"] = force
    else:
        SIMULATOR_STATE["force_fail"] = not SIMULATOR_STATE["force_fail"]

    if latency_ms is not None:
        SIMULATOR_STATE["extra_latency_ms"] = max(0, latency_ms)

    return {
        "message": "Siebel Mock state updated",
        "simulator_state": SIMULATOR_STATE,
    }


@app.post("/admin/config")
async def configure_simulator(config: FailConfigRequest):
    """Configura parámetros de falla y latencia del simulador."""
    if config.force_fail is not None:
        SIMULATOR_STATE["force_fail"] = config.force_fail
    if config.extra_latency_ms is not None:
        SIMULATOR_STATE["extra_latency_ms"] = max(0, config.extra_latency_ms)
    if config.fail_rate is not None:
        SIMULATOR_STATE["fail_rate"] = min(1.0, max(0.0, config.fail_rate))

    return {"simulator_state": SIMULATOR_STATE}


@app.get("/admin/status")
async def get_simulator_status():
    return {"simulator_state": SIMULATOR_STATE}


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)
