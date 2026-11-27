"""
Genera entre 30 y 50 archivos .md sintéticos en español chileno para la
knowledge base RAG de Chat-Phone EP3.

Bloques temáticos:
  1. Boletas y pagos
  2. Soporte técnico
  3. Planes y portabilidad
  4. Bajas y reclamos

Se deja fuera intencionalmente temas ajenos (venta de televisores,
promociones futuras) para validar RF4 (anti-alucinación).
"""

import pathlib

KB_DIR = pathlib.Path(__file__).resolve().parent / "knowledge_base"

ARTICLES: list[dict] = [
    # BLOQUE 1: BOLETAS Y PAGOS (artículos 01–12)
    {
        "filename": "01_fecha_vencimiento_boleta.md",
        "content": """# ¿Cuándo vence mi boleta?

Tu boleta se emite el día **5 de cada mes** y tiene plazo de pago hasta el **día 25 del mismo mes**.

## ¿Dónde veo la fecha exacta?
- Ingresa a **Mi Cuenta** en [www.chatphone.cl](https://www.chatphone.cl) con tu RUT y clave.
- También puedes revisar el correo electrónico con tu boleta digital.

## Recordatorios automáticos
Enviamos un SMS y un email **3 días antes** del vencimiento. Si no los recibes, revisa tu carpeta de spam o actualiza tus datos de contacto llamando al **600 600 1234**.
""",
    },
    {
        "filename": "02_corte_por_no_pago.md",
        "content": """# ¿Me van a cortar el servicio si no pago?

Si tu boleta no es pagada dentro de los **15 días posteriores al vencimiento**, se procederá a la **suspensión parcial** del servicio (solo llamadas salientes). Tras **30 días de mora**, se realiza el **corte total** del servicio.

## ¿Cómo evitar el corte?
1. Paga antes de la fecha de vencimiento.
2. Activa el **pago automático (PAC)** desde Mi Cuenta.
3. Si tienes dificultades, solicita un **convenio de pago** llamando al 600 600 1234.

## Reconexión
Una vez pagada la deuda, el servicio se restablece en un máximo de **4 horas hábiles**.
""",
    },
    {
        "filename": "03_convenios_de_pago.md",
        "content": """# Convenios de pago

Si debes varias boletas y no puedes pagar todo de una vez, ofrecemos **convenios de pago** en cuotas.

## Requisitos
- Tener al menos **2 boletas vencidas**.
- Llamar al **600 600 1234** o acudir a una sucursal con tu cédula de identidad.

## Condiciones
- Se puede fraccionar en **hasta 6 cuotas** sin interés.
- El convenio mantiene el servicio activo mientras cumplas con las fechas pactadas.
- Si incumples una cuota, el convenio se anula y se procede al corte del servicio.
""",
    },
    {
        "filename": "04_reclamo_cobro_indebido.md",
        "content": """# Reclamo por cobro indebido

Si en tu boleta aparece un cobro que no reconoces, puedes reclamar de las siguientes formas:

## Canales de reclamo
1. **Online:** Ingresa a Mi Cuenta > Boletas > Reclamar cobro.
2. **Teléfono:** Llama al 600 600 1234, opción 3.
3. **Sucursal:** Acude con tu boleta y cédula de identidad.

## Plazos
- Chat-Phone tiene **10 días hábiles** para responder tu reclamo.
- Si la respuesta no te satisface, puedes escalar a **SUBTEL** (www.subtel.gob.cl) o **SERNAC** (www.sernac.cl).

## Ajuste de boleta
Si el reclamo es procedente, se emite una **nota de crédito** en tu próxima boleta.
""",
    },
    {
        "filename": "05_medios_de_pago.md",
        "content": """# ¿Dónde y cómo puedo pagar mi boleta?

Tienes múltiples opciones para pagar tu boleta Chat-Phone:

## Pago online
- **Mi Cuenta** en www.chatphone.cl (tarjeta de crédito/débito, transferencia).
- **App Chat-Phone** disponible en App Store y Google Play.

## Pago presencial
- **ServiPag** y **Caja Vecina** a lo largo de todo Chile.
- **Sucursales Chat-Phone** con efectivo, tarjeta o cheque.
- **Bancos:** BancoEstado, Banco de Chile, Santander (pago en caja o cajero automático).

## Pago automático (PAC)
Inscribe tu tarjeta de crédito o cuenta corriente en Mi Cuenta para que el pago se realice automáticamente cada mes.
""",
    },
    {
        "filename": "06_boleta_electronica.md",
        "content": """# Boleta electrónica

Chat-Phone emite **boleta electrónica** de forma predeterminada. Puedes acceder a ella en cualquier momento desde Mi Cuenta.

## ¿Cómo descargar mi boleta?
1. Ingresa a **Mi Cuenta** > **Boletas**.
2. Selecciona el mes que necesitas.
3. Haz clic en **Descargar PDF**.

## Cambiar a boleta en papel
Si prefieres recibir la boleta impresa por correo, llama al 600 600 1234. Ten presente que esto puede tener un costo adicional de **$990 mensual**.
""",
    },
    {
        "filename": "07_pago_con_tarjeta_credito.md",
        "content": """# ¿Puedo pagar con tarjeta de crédito?

Sí, aceptamos las siguientes tarjetas de crédito para el pago de boletas:

- Visa
- Mastercard
- American Express
- Diners Club
- CMR Falabella
- Tarjeta Cencosud

## ¿Dónde pago con tarjeta?
- **Online:** Mi Cuenta o App Chat-Phone.
- **Presencial:** Sucursales Chat-Phone.
- **PAC automático:** Inscribe tu tarjeta en Mi Cuenta.

## Cuotas
El pago en cuotas depende de tu banco emisor. Chat-Phone cobra el monto total; las cuotas son un acuerdo entre tú y tu banco.
""",
    },
    {
        "filename": "08_descuento_pago_automatico.md",
        "content": """# Descuento por pago automático

Al inscribirte en **pago automático (PAC)**, obtienes un **descuento del 5%** en tu boleta mensual.

## ¿Cómo activarlo?
1. Ingresa a **Mi Cuenta** > **Pago automático**.
2. Registra tu tarjeta de crédito o cuenta corriente.
3. El descuento se aplica desde la **siguiente boleta**.

## Condiciones
- El descuento aplica solo mientras el PAC esté activo.
- Si se rechaza el cargo por fondos insuficientes, el descuento se pierde ese mes.
""",
    },
    {
        "filename": "09_copia_boleta_anterior.md",
        "content": """# ¿Cómo obtengo una copia de mi boleta anterior?

Puedes descargar boletas de los últimos **12 meses** desde Mi Cuenta.

## Pasos
1. Ingresa a **Mi Cuenta** con tu RUT y clave.
2. Ve a la sección **Boletas**.
3. Selecciona el mes deseado y haz clic en **Descargar PDF**.

## ¿Necesitas una boleta más antigua?
Llama al **600 600 1234** y solicita el reenvío por correo electrónico. Las boletas con más de 12 meses pueden demorar **hasta 5 días hábiles**.
""",
    },
    {
        "filename": "10_fraccionamiento_boleta.md",
        "content": """# ¿Puedo fraccionar el pago de mi boleta?

Si tu boleta supera los **$50.000**, puedes solicitar fraccionamiento:

## Opciones
- **2 cuotas** sin interés (pago el día 15 y 30 del mes).
- **3 cuotas** con un recargo del 1,5% mensual.

## ¿Cómo solicitar?
- Llama al **600 600 1234**, opción 2.
- En sucursal con tu cédula de identidad.

**Nota:** Esta opción no está disponible si ya tienes un convenio de pago activo.
""",
    },
    {
        "filename": "11_cuota_mensual_plan.md",
        "content": """# ¿Cuánto cuesta la cuota mensual de mi plan?

El valor mensual depende del plan contratado:

| Plan | Velocidad Internet | TV | Teléfono | Precio mensual |
|------|--------------------|----|----------|----------------|
| Básico | 100 Mbps | No | No | $14.990 |
| Hogar | 300 Mbps | 90 canales | Sí | $24.990 |
| Premium | 600 Mbps | 150 canales HD | Sí | $39.990 |
| Ultra | 1 Gbps | 200 canales HD+4K | Sí | $54.990 |

Consulta tu plan exacto en **Mi Cuenta** o llamando al **600 600 1234**.
""",
    },
    {
        "filename": "12_que_incluye_boleta.md",
        "content": """# ¿Qué incluye mi boleta?

Tu boleta mensual detalla:

1. **Cargo fijo:** Valor del plan contratado.
2. **Cargos adicionales:** Canales premium, equipos en arriendo, seguros.
3. **Consumos variables:** Llamadas a celular (si aplica), roaming.
4. **Descuentos:** Promociones activas, descuento PAC.
5. **IVA (19%):** Aplicado sobre el subtotal.

Si tienes dudas sobre algún ítem, ingresa a Mi Cuenta > Boletas > **Ver detalle** o llama al 600 600 1234.
""",
    },

    # BLOQUE 2: SOPORTE TÉCNICO (artículos 13–24)
    {
        "filename": "13_caida_fibra_optica.md",
        "content": """# Se me cayó la fibra óptica

Si tu internet de fibra óptica dejó de funcionar, sigue estos pasos antes de llamar a soporte:

## Diagnóstico rápido
1. Verifica que el **cable de fibra** (amarillo) esté bien conectado al ONT (caja blanca).
2. Revisa si la luz **LOS** del ONT está en **rojo** (indica corte de fibra) o apagada (normal).
3. Desconecta el ONT de la corriente, espera **30 segundos** y vuélvelo a conectar.
4. Espera **3 minutos** a que las luces se estabilicen.

## Si la luz LOS sigue roja
Esto indica un corte físico de la fibra. **No manipules el cable.** Agenda una visita técnica llamando al **600 600 1234**, opción 1.

## Corte masivo
Revisa en [estado.chatphone.cl](https://estado.chatphone.cl) si hay una caída en tu sector.
""",
    },
    {
        "filename": "14_reinicio_router.md",
        "content": """# ¿Cómo reinicio el router?

El reinicio del router soluciona la mayoría de los problemas de conexión.

## Pasos
1. **Desconecta** el cable de energía del router.
2. Espera **30 segundos**.
3. **Reconecta** el cable de energía.
4. Espera entre **2 a 3 minutos** hasta que todas las luces se estabilicen.

## ¿Qué luces debo ver?
- **Power:** Verde fija (encendido).
- **Internet/WAN:** Verde fija (conexión activa).
- **Wi-Fi:** Verde parpadeante (tráfico de datos).
- **LOS:** Apagada (normal) o roja (problema de fibra).

Si después del reinicio el problema persiste, llama al **600 600 1234**.
""",
    },
    {
        "filename": "15_luz_roja_los.md",
        "content": """# La luz roja LOS: ¿qué significa?

La luz **LOS** (Loss of Signal) indica que el equipo ONT **no está recibiendo señal de fibra óptica**.

## Causas comunes
- Cable de fibra dañado o doblado.
- Corte de fibra en el edificio o poste.
- Desconexión accidental del conector.

## ¿Qué hacer?
1. **No manipules** el cable de fibra (es muy frágil).
2. Verifica que el conector verde/azul esté bien insertado en el ONT.
3. Revisa si hay obras o cortes en tu sector en [estado.chatphone.cl](https://estado.chatphone.cl).
4. Si persiste, agenda visita técnica al **600 600 1234**, opción 1.

**Importante:** La visita técnica es **sin costo** si el daño es responsabilidad de Chat-Phone.
""",
    },
    {
        "filename": "16_lentitud_wifi.md",
        "content": """# Mi internet está lento

Si experimentas lentitud en tu conexión, prueba lo siguiente:

## Diagnóstico
1. Haz un **test de velocidad** en [speedtest.chatphone.cl](https://speedtest.chatphone.cl) conectado por **cable Ethernet** (no Wi-Fi).
2. Si la velocidad por cable es correcta, el problema es el **Wi-Fi**.

## Mejorar el Wi-Fi
- Ubica el router en un lugar **central** y **elevado**.
- Aléjalo de **microondas, espejos y paredes gruesas**.
- Conecta dispositivos exigentes (PC, Smart TV) por **cable Ethernet**.
- Cambia el canal Wi-Fi desde la configuración del router (192.168.1.1).

## ¿Lento por cable también?
Llama al **600 600 1234** para que un técnico revise tu línea de forma remota.
""",
    },
    {
        "filename": "17_cambio_clave_wifi.md",
        "content": """# ¿Cómo cambio la clave del Wi-Fi?

## Desde el navegador
1. Conéctate al Wi-Fi actual.
2. Abre un navegador y escribe **192.168.1.1**.
3. Ingresa con usuario: `admin` y clave: `admin` (o la que configuraste).
4. Ve a **Wireless** > **Security**.
5. Cambia la contraseña en el campo **WPA Pre-Shared Key**.
6. Guarda los cambios.

## Desde la App Chat-Phone
1. Abre la app y ve a **Mi Wi-Fi**.
2. Toca **Cambiar clave**.
3. Ingresa la nueva contraseña (mínimo 8 caracteres).

## Recomendaciones
- Usa una clave de al menos **12 caracteres** con mayúsculas, minúsculas y números.
- Evita datos personales como tu RUT o fecha de nacimiento.
""",
    },
    {
        "filename": "18_wifi_no_llega_segundo_piso.md",
        "content": """# El Wi-Fi no llega al segundo piso

Si la señal Wi-Fi no cubre toda tu casa, considera estas soluciones:

## Opciones
1. **Repetidor Wi-Fi Chat-Phone:** Arriéndalo por **$2.990/mes**. Extiende la señal hasta 50 m².
2. **Sistema Mesh:** Kit de 2 nodos por **$5.990/mes**. Cobertura total para casas grandes.
3. **Cable Ethernet:** La solución más estable para dispositivos fijos.

## ¿Cómo solicitar un repetidor?
- Llama al **600 600 1234**, opción 1.
- En Mi Cuenta > **Equipos adicionales**.
- En cualquier sucursal Chat-Phone.

## Tip
Coloca el router en el **punto central** de la casa, idealmente en el **primer piso** en un lugar elevado.
""",
    },
    {
        "filename": "19_decodificador_no_funciona.md",
        "content": """# No me funciona el decodificador de televisión

## Solución rápida
1. Verifica que el decodificador esté **encendido** (luz LED verde).
2. Desconéctalo de la corriente, espera **30 segundos**, y reconéctalo.
3. Revisa que el cable **HDMI** esté bien conectado al televisor.
4. Asegúrate de que el TV esté en la **entrada HDMI correcta**.

## ¿Se ve la pantalla negra con mensaje de error?
- **Error E01:** Sin señal. Reinicia el decodificador.
- **Error E04:** Tarjeta no detectada. Reinserta la tarjeta del deco.
- **Error E10:** Suscripción vencida. Llama al 600 600 1234.

## ¿Pantalla pixelada o congelada?
Reinicia el decodificador. Si persiste, llama al soporte técnico.
""",
    },
    {
        "filename": "20_agendar_visita_tecnica.md",
        "content": """# ¿Cómo agendo una visita técnica?

## Canales para agendar
1. **Teléfono:** 600 600 1234, opción 1.
2. **Mi Cuenta:** Sección Soporte > Agendar visita.
3. **App Chat-Phone:** Soporte > Visita técnica.
4. **Chat en línea:** www.chatphone.cl.

## Horarios disponibles
- Lunes a viernes: 9:00 a 18:00 hrs.
- Sábados: 9:00 a 13:00 hrs.

## Costos
- **Sin costo** si el problema es de la red Chat-Phone.
- **$15.990** si el problema es del cableado interno del cliente o daño por uso indebido.

## Importante
Debe haber una persona mayor de 18 años en el domicilio al momento de la visita.
""",
    },
    {
        "filename": "21_internet_se_corta.md",
        "content": """# Se me corta el internet a cada rato

Las desconexiones intermitentes pueden tener varias causas:

## Verificaciones
1. **Cable de fibra:** Revisa que no esté doblado, aplastado ni pisado.
2. **Router:** Reinícialo (desconectar 30 seg y reconectar).
3. **Sobrecarga de dispositivos:** Si tienes más de 10 dispositivos conectados, el router puede saturarse.

## Soluciones
- Desconecta dispositivos que no estés usando.
- Actualiza el firmware del router (Mi Cuenta > Mi Wi-Fi > Actualizar).
- Solicita un **cambio de canal Wi-Fi** al 600 600 1234.

## Si persiste
Agenda una visita técnica para que un especialista revise la instalación completa.
""",
    },
    {
        "filename": "22_configurar_repetidor.md",
        "content": """# ¿Cómo configuro un repetidor Wi-Fi?

## Repetidor Chat-Phone (modelo CP-EXT200)
1. Enchufa el repetidor a **medio camino** entre el router y la zona sin señal.
2. Espera a que la luz **LED** parpadee en azul.
3. Presiona el botón **WPS** en el router durante 3 segundos.
4. Presiona el botón **WPS** en el repetidor dentro de los 2 minutos siguientes.
5. Cuando la luz se ponga **verde fija**, la conexión está lista.

## Repetidor propio (otra marca)
Consulta el manual del fabricante. Generalmente debes:
1. Conectarte al Wi-Fi del repetidor (nombre tipo `Repeater_Setup`).
2. Abrir el navegador e ingresar la IP del repetidor.
3. Seleccionar la red Chat-Phone y poner la clave.

## Soporte
Si necesitas ayuda, llama al **600 600 1234**, opción 1.
""",
    },
    {
        "filename": "23_telefono_fijo_sin_tono.md",
        "content": """# Mi teléfono fijo no tiene tono

## Diagnóstico
1. Verifica que el cable del teléfono esté conectado al puerto **TEL1** del router/ONT.
2. Prueba con **otro teléfono** para descartar falla del aparato.
3. Reinicia el router desconectando y reconectando después de 30 segundos.

## ¿Usas un teléfono inalámbrico?
- Revisa que la base esté encendida y cargada.
- Reregistra el auricular según el manual del fabricante.

## Si el problema persiste
Llama desde un celular al **600 600 1234**, opción 1, e indica que tu teléfono fijo no tiene tono. Un técnico realizará un diagnóstico remoto de tu línea.
""",
    },
    {
        "filename": "24_corte_de_luz_internet.md",
        "content": """# Se me cayó internet después de un corte de luz

Después de un corte eléctrico, los equipos pueden no reiniciarse correctamente.

## Solución
1. **Desconecta** el ONT y el router de la corriente.
2. Espera **1 minuto completo**.
3. Conecta **primero el ONT**, espera a que las luces se estabilicen (2-3 min).
4. Luego conecta **el router** y espera otros 2-3 minutos.

## ¿Por qué en ese orden?
El ONT necesita sincronizar con la central antes de que el router pueda obtener una IP válida.

## Si no vuelve
Es posible que el corte de luz haya dañado un equipo. Llama al **600 600 1234** para diagnóstico y eventual reemplazo sin costo.
""",
    },

    # BLOQUE 3: PLANES Y PORTABILIDAD (artículos 25–36)
    {
        "filename": "25_planes_fibra_disponibles.md",
        "content": """# Planes de fibra óptica disponibles

## Planes hogar

| Plan | Bajada | Subida | Precio |
|------|--------|--------|--------|
| Fibra 100 | 100 Mbps | 50 Mbps | $14.990/mes |
| Fibra 300 | 300 Mbps | 150 Mbps | $19.990/mes |
| Fibra 600 | 600 Mbps | 300 Mbps | $29.990/mes |
| Fibra Giga | 1 Gbps | 500 Mbps | $39.990/mes |

## ¿Qué incluyen?
- Router Wi-Fi 6 en comodato.
- Instalación **sin costo**.
- Sin límite de descarga.
- Soporte técnico 24/7.

## ¿Cómo contratar?
- Online en www.chatphone.cl/planes.
- Llamando al **600 600 1234**, opción 2.
- En cualquier sucursal.
""",
    },
    {
        "filename": "26_plan_con_television.md",
        "content": """# ¿Tienen plan con televisión incluida?

Sí, ofrecemos planes **dúo** (internet + TV) y **trío** (internet + TV + teléfono):

## Planes Dúo
| Plan | Internet | Canales | Precio |
|------|----------|---------|--------|
| Dúo 300 | 300 Mbps | 90 canales | $24.990/mes |
| Dúo 600 | 600 Mbps | 120 canales HD | $34.990/mes |

## Planes Trío
| Plan | Internet | Canales | Teléfono | Precio |
|------|----------|---------|----------|--------|
| Trío 300 | 300 Mbps | 90 canales | Ilimitado local | $29.990/mes |
| Trío Giga | 1 Gbps | 200 canales HD+4K | Ilimitado | $54.990/mes |

## Canales premium (adicional)
- HBO Max: +$5.990/mes
- Star+: +$6.990/mes
- Pack Deportes: +$8.990/mes
""",
    },
    {
        "filename": "27_portabilidad_numerica.md",
        "content": """# ¿Cómo funciona la portabilidad numérica?

La portabilidad numérica te permite **mantener tu número de teléfono** al cambiarte a Chat-Phone.

## Requisitos
- Tener tu línea **activa** con tu operador actual.
- Proporcionar tu **RUT** y el **número a portar**.
- No tener deuda pendiente con tu operador actual (en telefonía móvil).

## Proceso
1. Llama al **600 600 1234** o ve a una sucursal.
2. Firma el **formulario CAP** (Cambio de Compañía).
3. Chat-Phone gestiona todo con tu operador anterior.
4. El cambio se realiza en un máximo de **1 día hábil** (móvil) o **5 días hábiles** (fijo).

## ¿Pierdo servicio durante el cambio?
La interrupción es de **máximo 3 horas** y se realiza en horario de baja demanda.
""",
    },
    {
        "filename": "28_cambio_de_plan.md",
        "content": """# ¿Cómo cambio de plan?

## Subir de plan (upgrade)
- Puedes hacerlo en cualquier momento desde **Mi Cuenta** > **Mi Plan** > **Cambiar plan**.
- Se aplica un prorrateo en la boleta del mes.
- La nueva velocidad se activa en **máximo 2 horas**.

## Bajar de plan (downgrade)
- Solo se puede al **cumplir el período de permanencia** (si aplica).
- Llama al **600 600 1234** o ve a sucursal.
- Se hace efectivo desde el **próximo ciclo de facturación**.

## ¿Tiene costo?
- Upgrade: **Sin costo**.
- Downgrade: **Sin costo** si no tienes permanencia vigente.
""",
    },
    {
        "filename": "29_roaming_internacional.md",
        "content": """# Roaming internacional

## ¿Cómo activo el roaming?
1. Llama al **600 600 1234** al menos **48 horas antes** de tu viaje.
2. O actívalo desde **Mi Cuenta** > **Servicios** > **Roaming**.

## Tarifas
Las tarifas de roaming dependen del país de destino:

| Zona | Datos | Llamadas | SMS |
|------|-------|----------|-----|
| Sudamérica | $5.990/día (1 GB) | $290/min | $99/SMS |
| Norteamérica | $7.990/día (1 GB) | $390/min | $99/SMS |
| Europa | $9.990/día (500 MB) | $490/min | $149/SMS |

## Packs de roaming
- Pack Sudamérica 7 días: **$19.990** (5 GB + 100 min).
- Pack Mundial 7 días: **$29.990** (3 GB + 50 min).

## Importante
Desactiva las actualizaciones automáticas del celular para evitar consumo excesivo.
""",
    },
    {
        "filename": "30_esim_reposicion_chip.md",
        "content": """# eSIM y reposición de chip

## eSIM
Chat-Phone soporta **eSIM** para equipos compatibles (iPhone XS en adelante, Samsung S20 en adelante, Google Pixel 3 en adelante).

### Activación de eSIM
1. Solicítala en Mi Cuenta > **Servicios** > **eSIM** o en sucursal.
2. Recibirás un **código QR** por correo.
3. Escanea el QR desde **Ajustes** > **Red celular** > **Agregar plan**.
4. La activación es inmediata.

## Reposición de chip físico
Si perdiste o dañaste tu chip:
1. Ve a una **sucursal** con tu cédula de identidad.
2. Costo: **$2.990**.
3. Se activa en el momento y conservas tu número.

## Chip en modalidad de bloqueo
Si te robaron el celular, llama al **600 600 1234** para **bloquear la línea** inmediatamente.
""",
    },
    {
        "filename": "31_bolsas_gigas_adicionales.md",
        "content": """# Bolsas de gigas adicionales

Si se te acaban los datos de tu plan, puedes comprar bolsas adicionales:

| Bolsa | Datos | Vigencia | Precio |
|-------|-------|----------|--------|
| Mini | 1 GB | 24 horas | $990 |
| Básica | 3 GB | 7 días | $2.490 |
| Plus | 5 GB | 15 días | $3.990 |
| Mega | 10 GB | 30 días | $5.990 |

## ¿Cómo comprar?
- **SMS:** Envía `BOLSA` al 1234.
- **App Chat-Phone:** Sección Datos > Comprar bolsa.
- **Mi Cuenta:** www.chatphone.cl > Servicios > Bolsas.
- **USSD:** Marca `*123#` desde tu celular.

Las bolsas se **acumulan** a tus datos restantes del plan.
""",
    },
    {
        "filename": "32_permanencia_contrato.md",
        "content": """# ¿Hay permanencia en los planes?

## Planes con permanencia
- Algunos planes promocionales incluyen **12 o 18 meses de permanencia**.
- Si cancelas antes, se cobra una **multa proporcional** a los meses restantes.

## Cálculo de la multa
La multa corresponde al **valor del descuento recibido** por los meses que faltan. Ejemplo:
- Plan con descuento de $5.000/mes por 12 meses.
- Si cancelas al mes 6, la multa es: 6 × $5.000 = **$30.000**.

## Planes sin permanencia
- Los planes a **precio lista** (sin descuento promocional) **no tienen permanencia**.
- Puedes cancelarlos en cualquier momento sin multa.

## ¿Cómo saber si tengo permanencia?
Revisa en **Mi Cuenta** > **Mi contrato** o llama al **600 600 1234**.
""",
    },
    {
        "filename": "33_plan_teletrabajo.md",
        "content": """# Plan ideal para teletrabajo

Si trabajas desde casa, te recomendamos:

## Fibra 600 Teletrabajo
- **600 Mbps de bajada** / 300 Mbps de subida.
- **IP fija** incluida (ideal para VPN corporativa).
- Soporte técnico **prioritario** con SLA de 4 horas.
- Precio: **$34.990/mes**.

## ¿Por qué elegir este plan?
- Subida de 300 Mbps: ideal para **videoconferencias en HD** (Zoom, Meet, Teams).
- IP fija: necesaria para acceder a **sistemas corporativos con VPN**.
- SLA prioritario: si tu internet falla, te atendemos primero.

## Contratar
Llama al **600 600 1234**, opción 2, y menciona el plan **Teletrabajo**.
""",
    },
    {
        "filename": "34_linea_adicional.md",
        "content": """# ¿Puedo agregar una línea adicional a mi plan?

Sí, puedes agregar hasta **4 líneas adicionales** a tu plan de celular.

## Descuento por línea adicional
| Línea | Descuento |
|-------|-----------|
| 2ª línea | 20% de descuento |
| 3ª línea | 25% de descuento |
| 4ª línea | 30% de descuento |
| 5ª línea | 30% de descuento |

## ¿Cómo agregar?
1. Llama al **600 600 1234**, opción 2.
2. Ve a una sucursal con la cédula del nuevo titular.
3. Online en Mi Cuenta > **Agregar línea**.

## Requisitos
- El titular del plan principal debe autorizar la línea.
- Cada línea adicional puede tener un plan diferente.
""",
    },
    {
        "filename": "35_cap_online.md",
        "content": """# ¿Se puede hacer el CAP online?

Sí, el formulario de **Cambio de Compañía (CAP)** se puede completar de forma 100% online.

## Pasos
1. Ingresa a **www.chatphone.cl/portabilidad**.
2. Completa el formulario con:
   - Tu RUT
   - Número a portar
   - Operador actual
3. Elige el plan Chat-Phone que deseas.
4. Firma digitalmente el formulario CAP.
5. Recibirás una confirmación por SMS y email.

## Plazos
- **Telefonía móvil:** Cambio en 1 día hábil.
- **Telefonía fija:** Cambio en 5 días hábiles.

## ¿Puedo cancelar el CAP?
Sí, tienes **24 horas** después de firmarlo para arrepentirte sin costo.
""",
    },
    {
        "filename": "36_plan_con_netflix.md",
        "content": """# ¿Cuánto sale el plan con Netflix incluido?

## Plan Fibra + Netflix
| Plan | Internet | Netflix | Precio total |
|------|----------|---------|--------------|
| Fibra 300 + Netflix | 300 Mbps | Estándar (2 pantallas) | $27.990/mes |
| Fibra 600 + Netflix | 600 Mbps | Premium (4 pantallas 4K) | $39.990/mes |

## ¿Cómo activar Netflix?
1. Contrata el plan con Netflix en Mi Cuenta o llamando al 600 600 1234.
2. Recibirás un **enlace de activación** por correo electrónico.
3. Si ya tienes cuenta Netflix, vincúlala; si no, crea una nueva.

## Ventajas
- El cobro de Netflix va **incluido en tu boleta** Chat-Phone.
- Si ya pagas Netflix aparte, ahorras hasta **$4.000/mes** con el plan combo.
""",
    },

    # BLOQUE 4: BAJAS Y RECLAMOS (artículos 37–46)
    {
        "filename": "37_dar_de_baja_servicio.md",
        "content": """# ¿Cómo doy de baja el servicio?

## Canales de solicitud de baja
1. **Teléfono:** Llama al **600 600 1234**, opción 4.
2. **Sucursal:** Acude con tu cédula de identidad.
3. **Online:** Mi Cuenta > Mi contrato > **Solicitar baja**.

## Requisitos
- Ser el **titular** del contrato.
- Estar al día en los pagos (o pagar la deuda pendiente).

## Plazos
- La baja se hace efectiva al **cierre del ciclo de facturación** actual.
- Si tienes permanencia, se cobra la **multa proporcional**.

## Devolución de equipos
Debes devolver el router y el decodificador (si aplica) en un plazo de **15 días** en sucursal. De lo contrario se cobra el valor del equipo.
""",
    },
    {
        "filename": "38_reclamo_subtel.md",
        "content": """# ¿Cómo pongo un reclamo en SUBTEL?

Si Chat-Phone no resuelve tu problema, puedes escalar a la **Subsecretaría de Telecomunicaciones (SUBTEL)**.

## Pasos
1. Ingresa a **www.subtel.gob.cl** > **Reclamos**.
2. Completa el formulario con tu RUT, datos de contacto y detalle del reclamo.
3. Adjunta comprobantes (boletas, correos, capturas de pantalla).
4. SUBTEL notifica a Chat-Phone, que tiene **15 días hábiles** para responder.

## ¿Qué puede reclamar ante SUBTEL?
- Cobros indebidos.
- Calidad del servicio (velocidad, interrupciones).
- Incumplimiento de contrato.
- Problemas con la portabilidad.

## Importante
Antes de ir a SUBTEL, debes haber **reclamado primero a Chat-Phone** y tener un número de reclamo.
""",
    },
    {
        "filename": "39_reclamo_sernac.md",
        "content": """# ¿Cómo pongo un reclamo en SERNAC?

El **Servicio Nacional del Consumidor (SERNAC)** protege tus derechos como consumidor.

## ¿Cuándo recurrir al SERNAC?
- Publicidad engañosa.
- Cobros no autorizados.
- Incumplimiento de promociones u ofertas.
- Problemas con la terminación del contrato.

## Pasos
1. Ingresa a **www.sernac.cl** > **Ingresa tu reclamo**.
2. Selecciona la categoría **Telecomunicaciones**.
3. Detalla tu reclamo y adjunta evidencia.
4. SERNAC media entre tú y Chat-Phone para buscar solución.

## Plazos
- Chat-Phone tiene **10 días hábiles** para responder la mediación.
- Si no hay acuerdo, SERNAC puede iniciar una **demanda colectiva**.
""",
    },
    {
        "filename": "40_baja_por_portabilidad.md",
        "content": """# Dar de baja para ir a otra compañía

Si deseas cambiarte a otro operador, **no necesitas dar de baja primero**. El nuevo operador gestiona todo mediante el **formulario CAP**.

## Proceso
1. Contrata con el **nuevo operador** e indica que deseas portar tu número.
2. El nuevo operador envía el CAP a Chat-Phone.
3. La baja en Chat-Phone se ejecuta automáticamente al completarse la portabilidad.

## ¿Qué pasa con mi deuda?
- Si tienes deuda, igualmente puedes portarte.
- La deuda pendiente con Chat-Phone **sigue vigente** y debes pagarla.

## Permanencia
Si tienes cláusula de permanencia, se cobra la multa correspondiente en la **última boleta**.
""",
    },
    {
        "filename": "41_compensacion_caida_servicio.md",
        "content": """# Compensación por caída del servicio

Si experimentaste una interrupción del servicio, tienes derecho a compensación según la normativa vigente.

## ¿Cuándo aplica?
- Interrupción mayor a **6 horas continuas**.
- O más de **10 horas acumuladas** en un mes.

## ¿Cuánto me compensan?
El descuento en boleta corresponde al **proporcional de los días sin servicio**, calculado sobre el valor de tu plan.

## ¿Cómo solicitar?
1. Llama al **600 600 1234** con las fechas y horas de la interrupción.
2. O completa el formulario en Mi Cuenta > **Reclamos** > **Compensación**.
3. Chat-Phone verifica en sus registros técnicos.

## Plazo
La compensación se refleja en la **siguiente boleta** si es procedente.
""",
    },
    {
        "filename": "42_devolucion_equipos.md",
        "content": """# Devolución de equipos al dar de baja

Al dar de baja tu servicio, debes devolver los equipos entregados en comodato:

## Equipos a devolver
- **Router Wi-Fi** / ONT de fibra óptica.
- **Decodificador de TV** (si aplica).
- Cables y accesorios entregados en la instalación.

## ¿Dónde devolver?
En cualquier **sucursal Chat-Phone** con tu cédula de identidad.

## Plazo
Tienes **15 días hábiles** desde la fecha efectiva de baja.

## ¿Qué pasa si no devuelvo los equipos?
Se cobra el valor comercial del equipo en tu última boleta:
- Router: **$39.990**.
- Decodificador: **$29.990**.
""",
    },
    {
        "filename": "43_multa_baja_anticipada.md",
        "content": """# ¿Cuánto me cobran por baja anticipada?

## ¿Tienes cláusula de permanencia?
Revisa en **Mi Cuenta** > **Mi contrato**. Si tu plan tiene permanencia:

## Cálculo de la multa
```
Multa = Descuento mensual × Meses restantes de permanencia
```

### Ejemplo
- Descuento mensual: $5.000
- Permanencia: 12 meses
- Meses transcurridos: 4
- Meses restantes: 8
- **Multa: $5.000 × 8 = $40.000**

## ¿Cómo pago la multa?
Se cobra en la **última boleta** junto con el prorrateo del mes.

## Sin permanencia
Si tu plan no tiene cláusula de permanencia, la baja es **sin costo**.
""",
    },
    {
        "filename": "44_retracto_contratacion.md",
        "content": """# Derecho de retracto

Si contrataste un servicio de forma **remota** (online, teléfono o puerta a puerta), tienes derecho a retractarte.

## Plazo
**10 días corridos** desde la firma del contrato o desde que recibes el servicio (lo que ocurra después).

## ¿Cómo ejercer el retracto?
1. Llama al **600 600 1234** e indica que deseas retractarte.
2. O envía un correo a **retracto@chatphone.cl** con tu RUT y número de contrato.

## Efectos
- Se anula el contrato **sin costo ni multa**.
- Se te devuelve cualquier pago realizado en un plazo de **15 días hábiles**.
- Debes devolver los equipos en sucursal.

## Importante
El retracto **no aplica** si contrataste presencialmente en sucursal.
""",
    },
    {
        "filename": "45_derechos_consumidor_telco.md",
        "content": """# Tus derechos como consumidor de telecomunicaciones

Como cliente de servicios de telecomunicaciones en Chile, tienes los siguientes derechos:

## Derechos principales
1. **Información clara:** Conocer las condiciones, precios y restricciones de tu plan antes de contratar.
2. **Calidad mínima:** Recibir al menos el **70% de la velocidad contratada** medida por cable.
3. **Portabilidad:** Cambiarte de operador manteniendo tu número.
4. **Reclamo:** Presentar reclamos ante el operador, SUBTEL y SERNAC.
5. **Compensación:** Ser compensado por interrupciones prolongadas del servicio.
6. **Retracto:** Arrepentirte de una contratación remota en 10 días.
7. **Privacidad:** Que tus datos personales sean protegidos (Ley 19.628).

## ¿Dónde informarte?
- **SUBTEL:** www.subtel.gob.cl
- **SERNAC:** www.sernac.cl
""",
    },
    {
        "filename": "46_baja_linea_celular.md",
        "content": """# Dar de baja la línea de celular

## ¿Cómo solicitar la baja?
1. **Teléfono:** 600 600 1234, opción 4.
2. **Sucursal:** Con cédula del titular.
3. **Online:** Mi Cuenta > Mi Plan Móvil > Solicitar baja.

## Requisitos
- Ser el titular de la línea.
- Si la línea está en un plan familiar, solo el titular principal puede darla de baja.

## ¿Puedo conservar mi número?
Sí, si te cambias a otro operador mediante **portabilidad (CAP)**. Si das de baja sin portabilidad, el número se pierde definitivamente después de **30 días**.

## Chip y eSIM
- El chip físico queda inutilizado.
- La eSIM se desactiva automáticamente.
""",
    },
]

# Archivo RF9 para demo de reindexación en vivo
RF9_ARTICLE = {
    "filename": "promo_nueva_rf9.md",
    "content": """# Promoción Especial Navidad 2024

## ¡50% de descuento en tu primer mes!

Chat-Phone te regala el **50% de descuento** en la primera boleta al contratar cualquier plan de fibra óptica.

## Condiciones
- Válido para **nuevas contrataciones** entre el 1 y el 31 de diciembre de 2024.
- Aplica a planes Fibra 100, 300, 600 y Giga.
- Permanencia de **12 meses**.
- No acumulable con otras promociones.

## ¿Cómo acceder?
1. Llama al **600 600 1234** y menciona el código **NAVIDAD2024**.
2. O contrata online en www.chatphone.cl/promo-navidad.
3. En sucursal, pide la promo navideña.

## Ejemplo
Plan Fibra 600 ($29.990/mes):
- Primer mes: **$14.995**
- Desde el segundo mes: $29.990

¡No te lo pierdas!
""",
}


def main():
    # Crear directorio knowledge_base
    KB_DIR.mkdir(parents=True, exist_ok=True)

    # Escribir artículos del knowledge base
    for article in ARTICLES:
        filepath = KB_DIR / article["filename"]
        filepath.write_text(article["content"].strip(), encoding="utf-8")
        print(f"  ✅ {filepath.name}")

    print(f"\n📚 {len(ARTICLES)} artículos generados en {KB_DIR}")

    # Escribir archivo RF9 en demo_docs/
    demo_dir = KB_DIR.parent / "demo_docs"
    demo_dir.mkdir(parents=True, exist_ok=True)
    rf9_path = demo_dir / RF9_ARTICLE["filename"]
    rf9_path.write_text(RF9_ARTICLE["content"].strip(), encoding="utf-8")
    print(f"  ✅ {rf9_path} (RF9 demo)")


if __name__ == "__main__":
    main()
