"""Pruebas unitarias y de integración del sistema Chat-Phone."""

import asyncio
import os
import pathlib
import shutil
import sys

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

# Configurar entorno de prueba aislado antes de importar api.main
TEST_CHROMA_DIR = str(ROOT_DIR / "chroma_data_pytest")
os.environ["CHROMA_PERSIST_DIR"] = TEST_CHROMA_DIR
os.environ["API_KEY"] = "test-api-key"
os.environ["RATE_LIMIT_RPM"] = "100"
os.environ["GEMINI_API_KEY"] = ""
os.environ["RABBITMQ_HOST"] = "127.0.0.1"
os.environ["DATABASE_URL"] = "postgresql://chatphone:chatphone_secret@127.0.0.1:5432/chatphone_db"

from api.main import app, _rate_limit_store
from api.services.anonymizer import Anonymizer
from api.services.rag_service import RAGService
from api.services.router_ml import RouterML
from api.services.siebel_client import SiebelClient


@pytest.fixture(scope="module", autouse=True)
def cleanup_test_chroma():
    yield
    shutil.rmtree(TEST_CHROMA_DIR, ignore_errors=True)


@pytest.fixture(autouse=True)
def reset_rate_limit():
    _rate_limit_store.clear()
    os.environ["RATE_LIMIT_RPM"] = "100"
    yield


client = TestClient(app)


# 1. Anonymizer RUT
def test_anonymizer_rut():
    anon = Anonymizer()
    res = anon.anonymize("Mi RUT es 12.345.678-9 y el de mi socio 98765432-K")
    assert "<RUT>" in res.anonymized
    assert "12.345.678-9" not in res.anonymized
    assert "98765432-K" not in res.anonymized
    assert res.has_pii is True


# 2. Anonymizer Teléfono (sin confundir con RUT)
def test_anonymizer_phone():
    anon = Anonymizer()
    res = anon.anonymize("Llámame al +56912345678 o al 912345678 por favor")
    assert res.anonymized.count("<TELEFONO>") == 2
    assert "<RUT>" not in res.anonymized
    assert "912345678" not in res.anonymized


# 3. Anonymizer Email
def test_anonymizer_email():
    anon = Anonymizer()
    res = anon.anonymize("Envía la boleta a usuario.prueba@chatphone.cl")
    assert res.anonymized == "Envía la boleta a <EMAIL>"
    assert res.replacements[0]["tipo"] == "EMAIL"


# 4. Auth: Rechazo sin credenciales
def test_auth_unauthorized():
    resp = client.post(
        "/api/v1/chat",
        json={"cliente_id": "12345", "canal": "web", "mensaje": "Hola"},
    )
    assert resp.status_code == 401


# 5. Auth: Emisión y uso de JWT Bearer
def test_auth_jwt_flow():
    tok_resp = client.post(
        "/api/v1/auth/token",
        json={"api_key": "test-api-key", "subject": "pytest-user"},
    )
    assert tok_resp.status_code == 200
    token = tok_resp.json()["access_token"]

    chat_resp = client.post(
        "/api/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"cliente_id": "12345", "canal": "web", "mensaje": "Se me cayó la fibra óptica"},
    )
    assert chat_resp.status_code == 200
    assert chat_resp.json()["ruta_tomada"] == "RAG_FAQ"


# 6. Auth: Acceso con X-API-Key
def test_auth_api_key():
    resp = client.post(
        "/api/v1/chat",
        headers={"X-API-Key": "test-api-key"},
        json={"cliente_id": "12345", "canal": "app", "mensaje": "¿Cuándo vence mi boleta?"},
    )
    assert resp.status_code == 200
    assert "request_id" in resp.json()


# 7. Router ML + Explicabilidad (IE2)
def test_router_ml_and_explainability():
    router = RouterML()
    cases = {
        "Se me cayó la fibra óptica": "RAG_FAQ",
        "¿Cuál es el estado de mi reclamo número 123456?": "CONSULTA_SIEBEL",
        "Voy a poner un reclamo en SERNAC": "DERIVACION_HUMANA",
        "Quiero dar de baja mi plan ahora mismo": "BAJA_URGENTE",
    }
    for text, expected_cls in cases.items():
        res = router.predict_with_explanation(text)
        assert res["clase_predicha"] == expected_cls
        assert len(res["top_keywords"]) == 3
        assert abs(sum(res["probabilidades"].values()) - 1.0) < 0.01


# 8. RAG Service + Umbral Anti-alucinación (RF4)
def test_rag_search_and_threshold():
    rag = RAGService(persist_dir=TEST_CHROMA_DIR)
    if rag.collection.count() == 0:
        rag.index_directory(str(ROOT_DIR / "knowledge_base"))

    ok_res = rag.search_with_threshold("Se me cayó la fibra óptica y luz roja LOS")
    assert ok_res["has_good_match"] is True
    assert len(ok_res["results"]) > 0

    # Umbral estricto para verificar filtro RF4
    strict_res = rag.search_with_threshold("Receta de pastel de choclo chileno", threshold=0.95)
    assert strict_res["has_good_match"] is False


# 9. Reindexación en caliente (RF9)
def test_rf9_live_reindexing():
    rf9_path = ROOT_DIR / "demo_docs" / "promo_nueva_rf9.md"
    assert rf9_path.exists()

    with open(rf9_path, "rb") as f:
        resp = client.post(
            "/api/v1/knowledge/index",
            headers={"X-API-Key": "test-api-key"},
            files={"file": ("promo_nueva_rf9.md", f, "text/markdown")},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "indexed"
    assert data["source"] == "promo_nueva_rf9.md"
    assert data["chunks_indexed"] >= 1


# 10. Circuit Breaker (CLOSED -> OPEN -> fast-fail)
def test_siebel_circuit_breaker():
    async def _run():
        cb_client = SiebelClient(
            base_url="http://127.0.0.1:59998",
            timeout=0.1,
            max_retries=1,
            failure_threshold=2,
            recovery_timeout=10.0,
        )
        r1 = await cb_client.get_customer_info("12345")
        assert r1["ok"] is False
        assert r1["circuit_state"] == "CLOSED"

        r2 = await cb_client.get_customer_info("12345")
        assert r2["circuit_state"] == "OPEN"

        r3 = await cb_client.get_customer_info("12345")
        assert r3["circuit_state"] == "OPEN"
        assert r3["escalar_humano"] is True
        assert r3["latencia_ms"] < 50

    asyncio.run(_run())


# 11. Rate Limiting (HTTP 429)
def test_rate_limiting():
    os.environ["RATE_LIMIT_RPM"] = "2"
    headers = {"X-API-Key": "test-api-key"}
    payload = {"cliente_id": "12345", "canal": "web", "mensaje": "Hola"}

    assert client.post("/api/v1/chat", headers=headers, json=payload).status_code == 200
    assert client.post("/api/v1/chat", headers=headers, json=payload).status_code == 200
    resp3 = client.post("/api/v1/chat", headers=headers, json=payload)
    assert resp3.status_code == 429


# 12. Cohorte 10% (10 consultas variadas) + Métricas
def test_cohort_10pct_and_metrics_summary():
    headers = {"X-API-Key": "test-api-key"}
    queries = [
        ("101", "web", "¿Cuándo vence mi boleta?"),
        ("102", "whatsapp", "Se me cayó la fibra óptica"),
        ("103", "app", "Quiero dar de baja el servicio urgente"),
        ("104", "web", "Voy a hacer un reclamo en SERNAC"),
        ("105", "web", "¿Cómo reinicio el router?"),
        ("106", "app", "¿Cuáles son los planes de fibra disponibles?"),
        ("107", "whatsapp", "¿Cómo activo el roaming internacional?"),
        ("108", "web", "¿Cómo cambio la clave del Wi-Fi?"),
        ("109", "web", "Mi RUT es 12.345.678-9 y no puedo pagar la boleta"),
        ("110", "app", "¿Dónde puedo pagar mi boleta?"),
    ]
    for cid, canal, msg in queries:
        r = client.post(
            "/api/v1/chat",
            headers=headers,
            json={"cliente_id": cid, "canal": canal, "mensaje": msg},
        )
        assert r.status_code == 200
        body = r.json()
        assert "interpretabilidad" in body
        assert body["latencia_ms"] < 3000

    summary = client.get("/api/v1/metrics/summary")
    assert summary.status_code == 200
    s_data = summary.json()
    assert s_data["total_interacciones"] >= 10
    assert s_data["tasa_contencion_pct"] >= 60.0

    esc = client.get("/api/v1/escalations")
    assert esc.status_code == 200
    assert len(esc.json()["escalations"]) >= 2
