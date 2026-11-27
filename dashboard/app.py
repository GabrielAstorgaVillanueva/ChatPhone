"""Dashboard en Streamlit con chat en vivo, métricas de negocio y reindexación de documentos."""

import os
import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://api:8000").rstrip("/")
API_KEY = os.getenv("API_KEY", "chatphone-api-key-2024")
HEADERS = {"X-API-Key": API_KEY}

st.set_page_config(
    page_title="Chat-Phone EP3 · Centro de Control IA",
    page_icon="📱",
    layout="wide",
)

st.title("📱 Chat-Phone EP3 — Atención al Cliente Telco con IA")
st.caption("Arquitectura Híbrida: Anonimización Ley 19.628 · Router ML Explicable · RAG Chroma · Gemini 2.5 Flash-Lite · Siebel Circuit Breaker")

tab1, tab2, tab3 = st.tabs([
    "💬 Chat en Vivo e Interpretabilidad",
    "📊 Panel de Decisión Empresarial",
    "🧠 Calidad IA y Reindexación (RF9)",
])

# Pestaña 1: Chat en vivo e interpretabilidad
with tab1:
    col_chat, col_interp = st.columns([1.15, 1])

    with col_chat:
        st.subheader("Conversación con el Cliente")

        c1, c2, c3 = st.columns([1, 1, 1.3])
        with c1:
            cliente_id = st.text_input("ID Cliente", value="12345")
        with c2:
            canal = st.selectbox("Canal", ["web", "whatsapp", "app"])
        with c3:
            st.write("")
            simular_caida = st.checkbox(
                "Simular caída de Siebel",
                value=st.session_state.get("siebel_fail", False),
            )
            if simular_caida != st.session_state.get("siebel_fail", False):
                st.session_state["siebel_fail"] = simular_caida
                try:
                    requests.post(
                        f"{API_BASE_URL}/api/v1/siebel/toggle-fail",
                        params={"force": str(simular_caida).lower()},
                        timeout=3,
                    )
                    st.toast(
                        f"Siebel Mock: {'CAÍDO (500)' if simular_caida else 'OPERATIVO'}"
                    )
                except Exception as exc:
                    st.warning(f"No se pudo cambiar estado de Siebel: {exc}")

        if "messages" not in st.session_state:
            st.session_state["messages"] = []
        if "last_interp" not in st.session_state:
            st.session_state["last_interp"] = None

        chat_container = st.container(height=420)
        with chat_container:
            for msg in st.session_state["messages"]:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])
                    if "meta" in msg:
                        st.caption(msg["meta"])

        prompt = st.chat_input("Escribe tu consulta (ej: 'Se me cayó la fibra', 'Mi RUT es 12.345.678-9 cuánto debo')...")
        if prompt:
            st.session_state["messages"].append({"role": "user", "content": prompt})
            try:
                resp = requests.post(
                    f"{API_BASE_URL}/api/v1/chat",
                    headers=HEADERS,
                    json={
                        "cliente_id": cliente_id,
                        "canal": canal,
                        "mensaje": prompt,
                    },
                    timeout=10,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    bot_text = data["respuesta"]
                    meta = (
                        f"Ruta: **{data['ruta_tomada']}** · "
                        f"Latencia: **{data['latencia_ms']} ms** · "
                        f"Escalado: {'Sí' if data.get('escalado_a_humano') else 'No'}"
                    )
                    st.session_state["messages"].append({
                        "role": "assistant",
                        "content": bot_text,
                        "meta": meta,
                    })
                    st.session_state["last_interp"] = data.get("interpretabilidad")
                    st.rerun()
                else:
                    st.error(f"Error API ({resp.status_code}): {resp.text}")
            except Exception as exc:
                st.error(f"Error conectando con API: {exc}")

    with col_interp:
        st.subheader("🔍 Panel de Interpretabilidad (IE2)")
        interp = st.session_state.get("last_interp")
        if not interp:
            st.info("Envía un mensaje en el chat para inspeccionar la anonimización, Router ML, RAG y latencia.")
        else:
            with st.expander("🛡️ Anonimización (Ley 19.628 / GDPR)", expanded=True):
                st.markdown(f"**Original:** `{interp.get('mensaje_original', '')}`")
                st.markdown(f"**Anonimizado:** `{interp.get('mensaje_anonimizado', '')}`")
                pii = interp.get("pii_detectada", [])
                if pii:
                    st.success(f"PII enmascarada: {len(pii)} elemento(s) ({', '.join(p['tipo'] for p in pii)})")
                else:
                    st.caption("No se detectó PII en el mensaje.")

            with st.expander("🧭 Router ML — Probabilidades y Keywords", expanded=True):
                ml = interp.get("router_ml", {})
                st.markdown(f"**Clase Predicha:** `{ml.get('clase_predicha', 'N/A')}`")
                probs = ml.get("probabilidades", {})
                if probs:
                    df_probs = pd.DataFrame(
                        list(probs.items()), columns=["Clase", "Probabilidad"]
                    ).set_index("Clase")
                    st.bar_chart(df_probs)
                kws = ml.get("top_keywords", [])
                if kws:
                    kw_str = " · ".join(f"`{k['palabra']}` ({k['score']:+.3f})" for k in kws)
                    st.markdown(f"**Top 3 Palabras Influyentes:** {kw_str}")

            with st.expander("📚 Fragmentos RAG (ChromaDB)", expanded=True):
                frags = interp.get("rag_fragmentos", [])
                if not frags:
                    st.caption("No se consultó RAG para esta ruta.")
                else:
                    for idx, frag in enumerate(frags, 1):
                        st.markdown(
                            f"**#{idx} `{frag['source']}`** — Similitud: `{frag['similarity_score']:.4f}`"
                        )
                        st.caption(frag["content"][:220] + ("..." if len(frag["content"]) > 220 else ""))

            with st.expander("⏱️ Desglose de Latencia (Target p95 < 3000 ms)", expanded=True):
                lat = interp.get("desglose_latencia_ms", {})
                cols_lat = st.columns(3)
                cols_lat[0].metric("Total", f"{lat.get('total', 0)} ms")
                cols_lat[1].metric("Router ML", f"{lat.get('router_ml', 0)} ms")
                cols_lat[2].metric("RAG + LLM", f"{lat.get('rag', 0) + lat.get('llm', 0)} ms")


# Pestaña 2: Panel de decisión empresarial
with tab2:
    st.subheader("KPIs Ejecutivos y Monitoreo en Tiempo Real")
    if st.button("🔄 Actualizar Métricas"):
        st.rerun()

    try:
        m_resp = requests.get(f"{API_BASE_URL}/api/v1/metrics/summary", timeout=4)
        metrics = m_resp.json() if m_resp.status_code == 200 else {}
    except Exception:
        metrics = {}

    contencion = metrics.get("tasa_contencion_pct", 0.0)
    espera_proyectada = max(2.0, round(8.0 - (contencion / 100.0) * 6.0, 1)) if metrics.get("total_interacciones", 0) > 0 else 8.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric(
        "% Contención Automática",
        f"{contencion:.1f}%",
        delta=f"{contencion - 60.0:+.1f}% vs meta 60%",
    )
    k2.metric(
        "Tiempo Espera Proyectado",
        f"{espera_proyectada} min",
        delta=f"{espera_proyectada - 8.0:+.1f} min (Base 8 min)",
        delta_color="inverse",
    )
    k3.metric(
        "Latencia Promedio / p95",
        f"{metrics.get('latencia_promedio_ms', 0)} ms",
        delta=f"p95: {metrics.get('latencia_p95_ms', 0)} ms",
    )
    k4.metric(
        "Tasa de Derivaciones",
        f"{metrics.get('tasa_derivacion_pct', 0):.1f}%",
        delta=f"{metrics.get('total_interacciones', 0)} interacciones",
    )

    st.divider()
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Distribución por Canal**")
        dist_canal = metrics.get("distribucion_canal", {})
        if dist_canal:
            st.bar_chart(pd.Series(dist_canal, name="Consultas"))
        else:
            st.info("Sin datos de canales aún.")

    with g2:
        st.markdown("**Distribución por Ruta Tomada**")
        dist_ruta = metrics.get("distribucion_ruta", {})
        if dist_ruta:
            st.bar_chart(pd.Series(dist_ruta, name="Consultas"))
        else:
            st.info("Sin datos de rutas aún.")

    st.divider()
    st.subheader("🚨 Derivaciones a Agente Humano (Tiempo Real)")
    try:
        e_resp = requests.get(f"{API_BASE_URL}/api/v1/escalations", timeout=4)
        escs = e_resp.json().get("escalations", []) if e_resp.status_code == 200 else []
        if escs:
            st.dataframe(pd.DataFrame(escs), use_container_width=True)
        else:
            st.info("No hay derivaciones registradas todavía.")
    except Exception as exc:
        st.warning(f"No se pudieron obtener derivaciones: {exc}")


# Pestaña 3: Métricas del modelo y reindexación en caliente
with tab3:
    col_ml, col_rf9 = st.columns([1.2, 1])

    with col_ml:
        st.subheader("📈 Métricas del Router ML (IE10)")
        try:
            ml_resp = requests.get(f"{API_BASE_URL}/api/v1/ml/metrics", timeout=4)
            if ml_resp.status_code == 200:
                ml_data = ml_resp.json()
                st.metric("Accuracy Global", f"{ml_data.get('accuracy', 0) * 100:.2f}%")
                rep = ml_data.get("classification_report", {})
                if rep:
                    st.markdown("**Reporte por Clase:**")
                    st.dataframe(pd.DataFrame(rep).T, use_container_width=True)
                cm = ml_data.get("confusion_matrix", {})
                if cm:
                    st.markdown("**Matriz de Confusión:**")
                    df_cm = pd.DataFrame(
                        cm["matrix"],
                        index=[f"Real: {c}" for c in cm["labels"]],
                        columns=[f"Pred: {c}" for c in cm["labels"]],
                    )
                    st.dataframe(df_cm, use_container_width=True)
            else:
                st.warning("No se pudo cargar ml_metrics.json desde la API.")
        except Exception as exc:
            st.warning(f"Error consultando métricas ML: {exc}")

    with col_rf9:
        st.subheader("📥 Reindexación en Caliente (RF9)")
        st.caption("Sube un archivo `.md` o `.txt` (ej. `demo_docs/promo_nueva_rf9.md`) para indexarlo en ChromaDB sin reiniciar contenedores.")

        uploaded = st.file_uploader("Seleccionar archivo (.md / .txt)", type=["md", "txt"])
        if uploaded is not None:
            if st.button("🚀 Indexar en ChromaDB ahora"):
                try:
                    files = {"file": (uploaded.name, uploaded.getvalue(), "text/markdown")}
                    idx_resp = requests.post(
                        f"{API_BASE_URL}/api/v1/knowledge/index",
                        headers=HEADERS,
                        files=files,
                        timeout=15,
                    )
                    if idx_resp.status_code == 200:
                        res_data = idx_resp.json()
                        st.success(
                            f"✅ Indexado `{res_data['source']}` "
                            f"({res_data['chunks_indexed']} chunks). "
                            f"Total en Chroma: {res_data['total_collection_documents']}"
                        )
                    else:
                        st.error(f"Error al indexar: {idx_resp.text}")
                except Exception as exc:
                    st.error(f"Error de conexión: {exc}")
