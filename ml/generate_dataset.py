"""Genera el dataset sintético (1.500 consultas telco en español chileno) para entrenar el router."""

import csv
import random
import pathlib

SEED = 42
random.seed(SEED)

OUTPUT_PATH = pathlib.Path(__file__).parent / "dataset_telco_cl.csv"

# Plantillas por clase — español chileno natural con modismos

TEMPLATES: dict[str, list[str]] = {
    "RAG_FAQ": [
        # Boletas y pagos
        "¿Cuándo vence mi boleta de este mes?",
        "Se me pasó la fecha de pago, ¿me van a cortar el servicio?",
        "Quiero saber cuánto debo en mi boleta",
        "¿Dónde puedo pagar la boleta del teléfono?",
        "¿Puedo pagar mi boleta en ServiPag?",
        "Me llegó un cobro que no corresponde en la boleta",
        "¿Cómo hago un reclamo por cobro indebido?",
        "¿Existen convenios de pago si debo varios meses?",
        "¿Hasta cuándo tengo plazo para pagar sin recargo?",
        "¿Puedo pagar con tarjeta de crédito?",
        "¿La boleta se puede pagar por internet?",
        "¿Dónde veo el detalle de mi boleta?",
        "¿Cuánto cuesta la cuota mensual de mi plan?",
        "¿Hay descuento por pago automático?",
        "¿Cómo activo el pago automático PAC?",
        "Se me cobró de más este mes",
        "¿Puedo pedir boleta electrónica?",
        "¿Cuándo me cortan si no pago?",
        "Necesito una copia de mi boleta anterior",
        "¿Puedo fraccionar el pago de mi boleta?",
        # Soporte técnico
        "Se me cayó la fibra óptica y no vuelve",
        "Mi internet está lento hace rato, ¿qué hago?",
        "La luz roja del módem dice LOS, ¿qué significa?",
        "¿Cómo reinicio el router?",
        "¿Cómo cambio la clave del Wi-Fi?",
        "El Wi-Fi no llega al segundo piso",
        "No me funciona el decodificador de tele",
        "¿Me pueden mandar un técnico a la casa?",
        "Se corta el internet a cada rato",
        "¿Qué hago si la luz del router está roja?",
        "Mi internet se pone muy lento en la noche",
        "No me carga ninguna página web",
        "¿Puedo mejorar la señal del Wi-Fi?",
        "El técnico no fue a la cita que pedí",
        "¿Cómo configuro un repetidor Wi-Fi?",
        "Me cambiaron el router y ahora anda peor",
        "¿Cuánto se demora en llegar el técnico?",
        "Mi teléfono fijo no tiene tono",
        "¿Puedo conectar mi propio router?",
        "Se me cayó internet después de un corte de luz",
        # Planes y portabilidad
        "¿Cuánto cuesta el plan de 100 megas?",
        "¿Cuáles son los planes de fibra disponibles?",
        "Quiero saber de los planes de internet hogar",
        "¿Tienen plan con televisión incluida?",
        "¿Qué plan me conviene si trabajo desde la casa?",
        "¿Puedo subir la velocidad de mi plan?",
        "¿Cómo funciona la portabilidad numérica?",
        "¿Cuánto se demora la portabilidad?",
        "Me quiero cambiar desde otra compañía",
        "¿El CAP se puede hacer online?",
        "¿Cuántas gigas incluye mi plan de celular?",
        "¿Tienen bolsas de datos adicionales?",
        "¿Cómo activo el roaming internacional?",
        "¿Puedo usar eSIM con ustedes?",
        "¿Dónde repongo mi chip?",
        "¿Puedo mantener mi número si me cambio de plan?",
        "¿Hay permanencia en los planes?",
        "¿Cuántos meses de permanencia tiene el plan?",
        "¿Cuánto sale el plan con Netflix incluido?",
        "¿Puedo agregar una línea adicional a mi plan?",
    ],
    "CONSULTA_SIEBEL": [
        "¿Cuál es el estado de mi reclamo número {ticket}?",
        "Necesito revisar mis datos de cliente",
        "¿Pueden actualizar mi dirección en el sistema?",
        "Quiero ver el historial de mis pagos",
        "¿Cuántas boletas debo?",
        "Necesito que me cambien el nombre del titular",
        "¿En qué estado está mi solicitud de portabilidad?",
        "Necesito una constancia de pago al día",
        "¿Pueden verificar si mi pago ya fue registrado?",
        "Me dijeron que iban a aplicar un descuento, ¿se hizo?",
        "¿Cuánto tiempo lleva mi reclamo sin resolver?",
        "Quiero ver los movimientos de mi cuenta",
        "¿Pueden confirmar mi número de cliente?",
        "Necesito el detalle de las llamadas de este mes",
        "¿Está registrado mi cambio de plan?",
        "Me prometieron una bonificación, no la veo reflejada",
        "Quiero saber si mi contrato tiene cláusula de permanencia",
        "¿Pueden enviarme el contrato por correo?",
        "Necesito actualizar mi RUT en la cuenta",
        "¿Pueden cambiar el correo asociado a mi cuenta?",
        "Quiero ver las facturas de los últimos 6 meses",
        "¿Se procesó mi solicitud de mudanza?",
        "¿Cuándo me instalan el servicio que contraté?",
        "Necesito confirmar la fecha de instalación",
        "¿Está activa mi línea telefónica?",
        "Me cambiaron de plan sin autorización, revisen por favor",
        "Quiero saber cuántos gigas he consumido este mes",
        "¿Se activó correctamente mi plan nuevo?",
        "¿Pueden revisar si tengo deuda pendiente?",
        "Necesito un certificado de que estoy al día",
    ],
    "DERIVACION_HUMANA": [
        "Quiero poner un reclamo en SUBTEL",
        "Voy a hacer un reclamo en SERNAC si no me solucionan",
        "Llevo 3 meses con el mismo problema y nadie me soluciona",
        "Exijo hablar con un supervisor ahora",
        "Necesito hablar con una persona real, no con un bot",
        "Quiero hacer un reclamo formal por mal servicio",
        "Me están cobrando un servicio que nunca contraté",
        "Estoy pensando en ir al juzgado de policía local",
        "Ya puse un reclamo en SERNAC y necesito seguimiento",
        "Llevo semanas sin internet y nadie se hace cargo",
        "Quiero que me indemnicen por los días sin servicio",
        "Me cortaron el servicio sin aviso, es ilegal",
        "El técnico dañó una pared y nadie responde",
        "Necesito hablar con el departamento legal",
        "Me están acosando con llamadas de cobranza indebida",
        "Voy a ir a la OTIC si siguen cobrándome de más",
        "Me niego a seguir hablando con un chatbot, páseme a un humano",
        "Necesito presentar un recurso de protección",
        "Me cambiaron el plan sin mi consentimiento, esto es fraude",
        "Exijo una compensación por la caída del servicio",
        "Es la tercera vez que llamo por lo mismo, ya me aburrí",
        "Voy a publicar esto en redes sociales si no lo resuelven",
        "Me están vulnerando mis derechos como consumidor",
        "Necesito un comprobante para mi reclamo en SUBTEL",
        "Quiero el número de mi reclamo para seguimiento legal",
        "Llevo esperando más de 30 minutos, esto es inaceptable",
        "Me dijeron que me devolvían la plata y nunca lo hicieron",
        "Necesito que un ejecutivo me llame de vuelta",
        "Me están mandando a dar vueltas entre departamentos",
        "Quiero poner un reclamo formal y que quede registrado",
    ],
    "BAJA_URGENTE": [
        "Quiero dar de baja mi servicio de internet",
        "Necesito cancelar mi plan ahora mismo",
        "Me quiero ir de esta compañía, cancelen todo",
        "Quiero dar de baja la línea de teléfono fijo",
        "Doy de baja el plan porque me voy del país",
        "Quiero anular el contrato porque me voy a otra empresa",
        "Cancélenme todo, internet, teléfono y tele",
        "Quiero la baja inmediata del servicio",
        "Ya no quiero el plan, me quiero salir",
        "Necesito que me cancelen el servicio de televisión",
        "Me quiero dar de baja pero quiero conservar el número",
        "¿Cuál es el procedimiento para dar de baja todo?",
        "Quiero terminar mi contrato anticipadamente",
        "Necesito cancelar antes de que me cobren otro mes",
        "Por favor den de baja mi servicio lo antes posible",
        "Ya contraté con otra compañía, cancelen mi plan",
        "Quiero la baja porque el servicio es pésimo",
        "Deseo desuscribirme del servicio de internet hogar",
        "Necesito baja inmediata, me están cobrando un servicio malo",
        "No quiero renovar el plan, quiero que se cancele",
        "¿Cómo doy de baja si estoy en permanencia?",
        "Quiero anular todo, estoy harto del servicio",
        "Cancelen mi cuenta, no quiero recibir más cobros",
        "Doy de baja porque la fibra nunca funcionó bien",
        "¿Cuánto me cobran por salirme del plan antes de tiempo?",
        "Necesito dar de baja y que me devuelvan el router",
        "Me quiero ir, ¿tienen multa por baja anticipada?",
        "Quiero dar de baja la línea {numero} ahora",
        "Cancelen todo de inmediato, no quiero más excusas",
        "Deseo terminar la relación contractual con ustedes",
    ],
}

# Variaciones adicionales para alcanzar >= 1500 filas

PREFIXES = [
    "Oye, ", "Hola, ", "Buenas, ", "Buenas tardes, ", "Buenas noches, ",
    "Mira, ", "Disculpa, ", "Perdón, ", "Oiga, ", "Por favor, ",
    "Necesito ayuda: ", "Una consulta: ", "Una pregunta: ", "Hola buenas, ",
    "Estimados, ", "Urgente: ", "Consulta rápida: ", "Me urge, ",
    "Buenos días, ", "",
]

SUFFIXES = [
    "", " porfa", " por favor", " ¿pueden ayudarme?", " gracias",
    " es urgente", " lo necesito hoy", " no sé qué hacer",
    " ya intenté de todo", " llevo horas esperando",
    " ojalá me ayuden", " estoy chato", " no aguanto más",
    " me tienen aburrido", "", "", "", "", "", "",
]

TYPO_VARIATIONS = {
    "internet": ["internec", "intenet", "interne", "interner"],
    "servicio": ["servision", "servisio", "servcio"],
    "boleta": ["voleta", "boleta", "bolta"],
    "teléfono": ["telefono", "fono", "telefno"],
    "fibra": ["fibra", "fibrs", "fibrra"],
    "reclamo": ["reclamo", "reclsmo", "reclam"],
}

TICKET_IDS = [str(random.randint(100000, 999999)) for _ in range(50)]
PHONE_NUMBERS = [f"+569{random.randint(10000000, 99999999)}" for _ in range(30)]

TARGET_PER_CLASS = 375  # 375 × 4 = 1500 exacto


def apply_variation(text: str) -> str:
    """Aplica variaciones naturales al texto."""
    text = text.replace("{ticket}", random.choice(TICKET_IDS))
    text = text.replace("{numero}", random.choice(PHONE_NUMBERS))

    # Aplicar typo ocasional (~10%)
    if random.random() < 0.10:
        for word, typos in TYPO_VARIATIONS.items():
            if word in text.lower():
                text = text.replace(word, random.choice(typos), 1)
                break

    # Variación de mayúsculas (~15%)
    if random.random() < 0.15:
        text = text.lower()
    elif random.random() < 0.08:
        text = text.upper()

    return text


def generate_rows(clase: str, templates: list[str], target: int) -> list[dict]:
    rows = []
    while len(rows) < target:
        for tpl in templates:
            if len(rows) >= target:
                break
            prefix = random.choice(PREFIXES)
            suffix = random.choice(SUFFIXES)
            texto = apply_variation(f"{prefix}{tpl}{suffix}")
            rows.append({"texto_consulta": texto, "clase_intencion": clase})
    return rows


def main():
    all_rows: list[dict] = []
    for clase, templates in TEMPLATES.items():
        rows = generate_rows(clase, templates, TARGET_PER_CLASS)
        all_rows.extend(rows)

    random.shuffle(all_rows)

    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["texto_consulta", "clase_intencion"])
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"✅ Dataset generado: {len(all_rows)} filas → {OUTPUT_PATH}")

    # Distribución
    from collections import Counter
    dist = Counter(r["clase_intencion"] for r in all_rows)
    for clase, n in sorted(dist.items()):
        print(f"   {clase}: {n}")


if __name__ == "__main__":
    main()
