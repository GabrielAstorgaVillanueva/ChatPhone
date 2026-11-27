"""Cliente para generar respuestas con Gemini usando los fragmentos recuperados por RAG."""

import os
import time
import logging
from typing import Optional

import google.generativeai as genai

logger = logging.getLogger(__name__)

# Configuración
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_TIMEOUT = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "4.0"))
RAG_SIMILARITY_THRESHOLD = float(os.getenv("RAG_SIMILARITY_THRESHOLD", "0.65"))

# System prompt estricto para atención telco
SYSTEM_PROMPT = """Eres un asistente virtual de Chat-Phone, una empresa de telecomunicaciones en Chile.

REGLAS ESTRICTAS:
1. SOLO responde con información de los fragmentos de la base de conocimiento proporcionados.
2. Si los fragmentos no contienen información relevante para la consulta, responde EXACTAMENTE:
   "No tengo información sobre ese tema. Te derivaré con un ejecutivo para ayudarte mejor."
3. NUNCA inventes datos, precios, plazos ni condiciones que no estén en los fragmentos.
4. Usa tono profesional pero cercano, como atención al cliente en Chile.
5. Tutea al cliente (usa "tú" en lugar de "usted").
6. Si la consulta menciona datos sensibles (RUT, teléfono, email), no los repitas en tu respuesta.
7. Responde de forma concisa y útil, máximo 3-4 párrafos.
8. Si la consulta es sobre dar de baja, derivar a humano o reclamos SUBTEL/SERNAC,
   menciona que lo derivarás a un ejecutivo especializado.

INFORMACIÓN DE CONTEXTO:
{context}
"""

# Respuesta de fallback cuando no hay match RAG
FALLBACK_RESPONSE = (
    "No tengo información sobre ese tema en mi base de conocimiento. "
    "Te derivaré con un ejecutivo para ayudarte mejor. "
    "¿Hay algo más en lo que pueda orientarte?"
)


class LLMGateway:
    """Gateway hacia Gemini 2.5 Flash-Lite."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        self.api_key = api_key or GEMINI_API_KEY
        self.model_name = model_name or GEMINI_MODEL
        self.timeout = timeout or GEMINI_TIMEOUT

        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
        else:
            self.model = None
            logger.warning(
                "GEMINI_API_KEY no configurada. LLM Gateway operará en modo fallback."
            )

    def generate_response(
        self,
        query: str,
        rag_results: list[dict],
        has_good_match: bool = True,
        max_similarity: float = 1.0,
    ) -> dict:
        """
        Genera una respuesta usando Gemini con contexto RAG.

        Args:
            query: Consulta del usuario (ya anonimizada).
            rag_results: Resultados de la búsqueda RAG.
            has_good_match: Si hay resultados sobre el umbral de similitud.
            max_similarity: Score de similitud máximo encontrado.

        Returns:
            Dict con respuesta, latencia y metadata.
        """
        start_time = time.time()

        # RF4: Si no hay match bueno, respuesta de fallback sin llamar al LLM
        if not has_good_match or max_similarity < RAG_SIMILARITY_THRESHOLD:
            latency_ms = int((time.time() - start_time) * 1000)
            return {
                "respuesta": FALLBACK_RESPONSE,
                "latencia_llm_ms": latency_ms,
                "modelo": self.model_name,
                "fallback": True,
                "motivo_fallback": f"Similitud máxima ({max_similarity:.2f}) bajo umbral ({RAG_SIMILARITY_THRESHOLD})",
                "tokens_usados": 0,
            }

        # Construir contexto con los fragmentos RAG
        context_parts = []
        for i, result in enumerate(rag_results, 1):
            context_parts.append(
                f"[Fragmento {i} — Fuente: {result['source']} — "
                f"Similitud: {result['similarity_score']:.2f}]\n"
                f"{result['content']}"
            )
        context = "\n\n---\n\n".join(context_parts) if context_parts else "Sin contexto disponible."

        # Preparar el prompt
        system = SYSTEM_PROMPT.format(context=context)
        user_prompt = f"Consulta del cliente: {query}"

        # Si no hay API key, retornar fallback
        if not self.model:
            latency_ms = int((time.time() - start_time) * 1000)
            return {
                "respuesta": f"[MODO SIN API KEY] Contexto encontrado ({len(rag_results)} fragmentos). "
                             f"Configura GEMINI_API_KEY para respuestas generadas por IA.",
                "latencia_llm_ms": latency_ms,
                "modelo": self.model_name,
                "fallback": True,
                "motivo_fallback": "API key no configurada",
                "tokens_usados": 0,
                "rag_context": context_parts,
            }

        # Llamar a Gemini enviando las instrucciones de sistema + contexto RAG + consulta
        try:
            full_prompt = f"{system}\n\n{user_prompt}"
            response = self.model.generate_content(
                contents=full_prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=512,
                ),
                request_options={"timeout": self.timeout},
            )

            latency_ms = int((time.time() - start_time) * 1000)

            return {
                "respuesta": response.text.strip(),
                "latencia_llm_ms": latency_ms,
                "modelo": self.model_name,
                "fallback": False,
                "tokens_usados": getattr(
                    response, "usage_metadata", {}
                ),
            }

        except Exception as e:
            latency_ms = int((time.time() - start_time) * 1000)
            logger.error(f"Error en Gemini API: {e}")

            # Fallback: responder con los fragmentos RAG directamente
            fallback_text = (
                "Disculpa, estoy experimentando dificultades técnicas. "
                "Basándome en nuestra base de conocimiento, esta información "
                "puede ser útil:\n\n"
            )
            for result in rag_results[:2]:
                fallback_text += f"📄 {result['source']}:\n{result['content'][:300]}...\n\n"
            fallback_text += "Para más detalles, llama al 600 600 1234."

            return {
                "respuesta": fallback_text,
                "latencia_llm_ms": latency_ms,
                "modelo": self.model_name,
                "fallback": True,
                "motivo_fallback": f"Error API: {str(e)}",
                "tokens_usados": 0,
            }


# Instancia global singleton
_llm_instance: Optional[LLMGateway] = None


def get_llm_gateway() -> LLMGateway:
    """Singleton del LLM Gateway."""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LLMGateway()
    return _llm_instance
