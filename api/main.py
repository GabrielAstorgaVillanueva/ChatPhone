"""API principal de Chat-Phone: autenticación, rate limit, orquestación de chat y métricas."""

import json
import logging
import os
import pathlib
import time
import uuid
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import BackgroundTasks, Depends, FastAPI, File, Header, HTTPException, Request, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from api.services.anonymizer import get_anonymizer
from api.services.db_service import get_db_service
from api.services.llm_gateway import get_llm_gateway
from api.services.queue_client import get_queue_client
from api.services.rag_service import get_rag_service
from api.services.router_ml import get_router
from api.services.siebel_client import get_siebel_client

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [API] %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

# Configuración base
API_SECRET_KEY = os.getenv("API_SECRET_KEY", "supersecretkey_change_me")
API_KEY = os.getenv("API_KEY", "chatphone-api-key-2024")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_MINUTES = int(os.getenv("JWT_EXPIRATION_MINUTES", "60"))
RATE_LIMIT_RPM = int(os.getenv("RATE_LIMIT_RPM", "60"))

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent

app = FastAPI(
    title="Chat-Phone EP3 API Gateway",
    description="Chatbot Inteligente Telco con Anonimización, Router ML Explicable, RAG y Circuit Breaker.",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Guarda timestamps por IP para controlar el límite por minuto
_rate_limit_store: dict[str, list[float]] = defaultdict(list)


def check_rate_limit(request: Request):
    """Aplica rate limiting por IP."""
    limit = int(os.getenv("RATE_LIMIT_RPM", str(RATE_LIMIT_RPM)))
    if limit <= 0:
        return

    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    window_start = now - 60.0

    timestamps = [ts for ts in _rate_limit_store[client_ip] if ts > window_start]
    if len(timestamps) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit excedido ({limit} req/min). Intenta nuevamente en unos segundos.",
        )
    timestamps.append(now)
    _rate_limit_store[client_ip] = timestamps


# Autenticación JWT / X-API-Key
def create_jwt_token(subject: str = "chatphone-client") -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRATION_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, API_SECRET_KEY, algorithm=JWT_ALGORITHM)


def verify_auth(
    authorization: Optional[str] = Header(default=None),
    x_api_key: Optional[str] = Header(default=None),
) -> str:
    """Valida Authorization: Bearer <JWT> o X-API-Key: <KEY>."""
    expected_api_key = os.getenv("API_KEY", API_KEY)

    if x_api_key and x_api_key == expected_api_key:
        return "api_key_user"

    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1].strip()
        try:
            payload = jwt.decode(token, API_SECRET_KEY, algorithms=[JWT_ALGORITHM])
            return payload.get("sub", "jwt_user")
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token JWT expirado",
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token JWT inválido",
            )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Autenticación requerida: envía 'Authorization: Bearer <JWT>' o 'X-API-Key: <KEY>'",
    )


# Schemas Pydantic
class ChatRequest(BaseModel):
    cliente_id: str = Field(..., examples=["12345"])
    canal: str = Field(default="web", examples=["web", "whatsapp", "app"])
    mensaje: str = Field(..., min_length=1, examples=["Se me cayó la fibra óptica"])


class TokenRequest(BaseModel):
    api_key: str
    subject: str = "dashboard-user"


class KnowledgeTextRequest(BaseModel):
    filename: str = Field(..., examples=["promo_nueva_rf9.md"])
    content: str = Field(..., min_length=5)


# Startup: Indexar KB automáticamente si Chroma está vacío
@app.on_event("startup")
def startup_event():
    try:
        rag = get_rag_service()
        if rag.collection.count() == 0:
            kb_dir = ROOT_DIR / "knowledge_base"
            if kb_dir.exists():
                res = rag.index_directory(str(kb_dir))
                logger.info(f"Knowledge base indexada al inicio: {res}")
    except Exception as exc:
        logger.warning(f"No se pudo auto-indexar al inicio: {exc}")


# Endpoints
@app.post("/api/v1/auth/token", tags=["Auth"])
async def issue_token(req: TokenRequest):
    """Emite un JWT válido a partir de la API Key."""
    expected_api_key = os.getenv("API_KEY", API_KEY)
    if req.api_key != expected_api_key:
        raise HTTPException(status_code=401, detail="API Key inválida")
    token = create_jwt_token(req.subject)
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in_minutes": JWT_EXPIRATION_MINUTES,
    }


def _dispatch_async_events(
    interaction_payload: dict, escalation_payload: Optional[dict]
) -> None:
    """Envía eventos a la cola en segundo plano sin bloquear el hilo HTTP."""
    queue_client = get_queue_client()
    published = queue_client.publish_metric(interaction_payload)
    if escalation_payload:
        queue_client.publish_escalation(escalation_payload)

    if not published:
        logger.debug("Cola no disponible en background; usando registro local.")


@app.post("/api/v1/chat", tags=["Chat"])
async def chat_endpoint(
    req: ChatRequest,
    background_tasks: BackgroundTasks,
    _rl: None = Depends(check_rate_limit),
    _user: str = Depends(verify_auth),
):
    """
    Orquestador síncrono de atención al cliente Chat-Phone:
      1. Anonimiza PII (Ley 19.628)
      2. Clasifica intención con Router ML explicable
      3. Enruta a RAG+LLM, Siebel CRM (Circuit Breaker) o Derivación Humana
      4. Publica métricas y derivaciones de forma asíncrona
    """
    t0 = time.time()
    request_id = str(uuid.uuid4())

    # 1. Anonimización (Ley 19.628)
    t_anon = time.time()
    anonymizer = get_anonymizer()
    anon_res = anonymizer.anonymize(req.mensaje)
    anon_ms = int((time.time() - t_anon) * 1000)

    # 2. Router ML con interpretabilidad
    t_ml = time.time()
    router = get_router()
    ml_res = router.predict_with_explanation(anon_res.anonymized)
    clase = ml_res["clase_predicha"]
    ml_ms = int((time.time() - t_ml) * 1000)

    # 3. Ejecución según ruta tomada
    ruta_tomada = clase
    respuesta = ""
    rag_fragments = []
    rag_ms = 0
    llm_ms = 0
    siebel_ms = 0
    siebel_info = None
    escalar_humano = False
    motivo_escalacion = ""

    if clase == "RAG_FAQ":
        t_rag = time.time()
        rag = get_rag_service()
        rag_search = rag.search_with_threshold(anon_res.anonymized)
        rag_ms = int((time.time() - t_rag) * 1000)
        rag_fragments = rag_search["all_results"]

        llm = get_llm_gateway()
        llm_res = llm.generate_response(
            query=anon_res.anonymized,
            rag_results=rag_search["results"],
            has_good_match=rag_search["has_good_match"],
            max_similarity=rag_search["max_similarity"],
        )
        llm_ms = llm_res.get("latencia_llm_ms", 0)
        respuesta = llm_res["respuesta"]

        if not rag_search["has_good_match"]:
            escalar_humano = True
            motivo_escalacion = "Baja similitud RAG (RF4 anti-alucinación)"

    elif clase == "CONSULTA_SIEBEL":
        siebel = get_siebel_client()
        siebel_res = await siebel.get_customer_info(req.cliente_id)
        siebel_ms = siebel_res.get("latencia_ms", 0)
        siebel_info = {
            "ok": siebel_res["ok"],
            "circuit_state": siebel_res["circuit_state"],
            "degraded": siebel_res["degraded"],
        }

        if siebel_res["ok"]:
            data = siebel_res["data"]
            reclamos_txt = (
                f"Tienes {len(data.get('reclamos', []))} reclamo(s) registrado(s)."
                if data.get("reclamos")
                else "No registras reclamos abiertos."
            )
            respuesta = (
                f"Hola {data.get('nombre', 'cliente')}, revisé tu cuenta (#{data.get('cliente_id')}): "
                f"tu plan actual es **{data.get('plan')}**, estado de cuenta **{data.get('estado_cuenta')}** "
                f"(deuda actual: ${data.get('deuda_actual', 0):,}, próxima boleta: ${data.get('boleta_mes', 0):,} "
                f"con vencimiento {data.get('fecha_vencimiento')}). {reclamos_txt}"
            )
        else:
            ruta_tomada = "FALLBACK_SIEBEL"
            escalar_humano = True
            motivo_escalacion = siebel_res.get("motivo", "Fallo Siebel CRM")
            respuesta = (
                "En este momento nuestro sistema de consultas de cuenta (Siebel) "
                "no está disponible. Para no hacerte esperar, he derivado tu caso "
                "prioritariamente a un ejecutivo humano que te contactará en breve."
            )

    elif clase in ("DERIVACION_HUMANA", "BAJA_URGENTE"):
        escalar_humano = True
        motivo_escalacion = (
            "Solicitud de baja urgente"
            if clase == "BAJA_URGENTE"
            else "Derivación a agente humano (reclamo complejo / SUBTEL / SERNAC)"
        )
        prioridad_msg = "CRÍTICA" if clase == "BAJA_URGENTE" else "ALTA"
        respuesta = (
            f"Entiendo tu situación. He registrado tu solicitud con prioridad **{prioridad_msg}** "
            "y te estoy conectando con un ejecutivo especializado de Chat-Phone para "
            "resolver tu caso directamente. Tu número de seguimiento es "
            f"`{request_id[:8].upper()}`."
        )

    total_ms = int((time.time() - t0) * 1000)

    # 4. Publicación asíncrona (Cola + fallback local)
    interaction_payload = {
        "id": request_id,
        "cliente_id": req.cliente_id,
        "canal": req.canal,
        "mensaje_original": req.mensaje,
        "mensaje_anonimizado": anon_res.anonymized,
        "ruta_tomada": ruta_tomada,
        "respuesta": respuesta,
        "latencia_ms": total_ms,
        "created_at": datetime.utcnow().isoformat(),
    }

    escalation_payload = None
    if escalar_humano:
        escalation_payload = {
            "interaction_id": request_id,
            "cliente_id": req.cliente_id,
            "motivo": motivo_escalacion,
            "prioridad": "CRITICA" if clase == "BAJA_URGENTE" else "ALTA",
            "estado": "PENDIENTE",
            "created_at": datetime.utcnow().isoformat(),
        }

    # Registrar en memoria inmediatamente (fallback) y despachar a cola en background
    db = get_db_service()
    db.record_local_fallback(interaction_payload, escalation_payload)
    background_tasks.add_task(
        _dispatch_async_events, interaction_payload, escalation_payload
    )

    return {
        "request_id": request_id,
        "respuesta": respuesta,
        "ruta_tomada": ruta_tomada,
        "escalado_a_humano": escalar_humano,
        "interpretabilidad": {
            "mensaje_original": req.mensaje,
            "mensaje_anonimizado": anon_res.anonymized,
            "pii_detectada": anon_res.replacements,
            "router_ml": ml_res,
            "rag_fragmentos": rag_fragments,
            "siebel": siebel_info,
            "desglose_latencia_ms": {
                "anonimizador": anon_ms,
                "router_ml": ml_ms,
                "rag": rag_ms,
                "llm": llm_ms,
                "siebel": siebel_ms,
                "total": total_ms,
            },
        },
        "latencia_ms": total_ms,
    }


@app.get("/api/v1/health", tags=["Observability"])
async def health_check():
    """Devuelve estado de servicios (Postgres, SQS/RabbitMQ, Chroma, Siebel CB)."""
    db_status = get_db_service().check_health()
    queue_status = get_queue_client().check_health()
    rag_stats = get_rag_service().get_stats()
    siebel_cb = get_siebel_client().circuit_breaker.get_status()

    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "postgres": db_status,
            "queue": queue_status,
            "chroma": {"status": "ok", **rag_stats},
            "siebel_circuit_breaker": siebel_cb,
        },
    }


@app.post("/api/v1/knowledge/index", tags=["Knowledge Base"])
async def reindex_knowledge(
    request: Request,
    file: Optional[UploadFile] = File(default=None),
    _user: str = Depends(verify_auth),
):
    """
    RF9: Reindexa un nuevo documento (.md/.txt) en ChromaDB sin reiniciar el contenedor.
    Acepta multipart/form-data (`file`) o JSON (`filename`, `content`).
    """
    rag = get_rag_service()

    if file is not None:
        raw_bytes = await file.read()
        content = raw_bytes.decode("utf-8")
        source = file.filename or "uploaded_doc.md"
    else:
        try:
            payload = await request.json()
            req_model = KnowledgeTextRequest(**payload)
            content = req_model.content
            source = req_model.filename
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Debes enviar un archivo ('file') o un JSON con 'filename' y 'content'.",
            )

    chunks = rag.index_document(content=content, source=source, metadata={"rf9": True})
    return {
        "status": "indexed",
        "source": source,
        "chunks_indexed": chunks,
        "total_collection_documents": rag.collection.count(),
    }


@app.get("/api/v1/metrics/summary", tags=["Observability"])
async def metrics_summary():
    """KPIs agregados consumidos por el dashboard."""
    return get_db_service().get_metrics_summary()


@app.get("/api/v1/escalations", tags=["Observability"])
async def list_escalations(limit: int = 50):
    """Últimas derivaciones registradas en base de datos."""
    return {"escalations": get_db_service().get_escalations(limit=limit)}


@app.post("/api/v1/siebel/toggle-fail", tags=["Resilience"])
async def toggle_siebel_fail(
    force: Optional[bool] = None,
    latency_ms: Optional[int] = None,
):
    """Simula o restablece fallas del CRM Siebel para probar el Circuit Breaker."""
    return await get_siebel_client().toggle_remote_fail(
        force=force, latency_ms=latency_ms
    )


@app.get("/api/v1/ml/metrics", tags=["ML"])
async def get_ml_metrics():
    """Retorna las métricas exportadas del Router ML (ml_metrics.json)."""
    metrics_path = ROOT_DIR / "ml" / "ml_metrics.json"
    if not metrics_path.exists():
        raise HTTPException(status_code=404, detail="ml_metrics.json no encontrado")
    return json.loads(metrics_path.read_text(encoding="utf-8"))
