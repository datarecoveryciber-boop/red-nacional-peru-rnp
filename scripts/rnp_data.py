"""Datos de diseño de la RNP - Avance 1 v2 (ajustado a las observaciones del docente en pizarra)."""

CITY = {
    "Lima": (-77.04, -12.05), "Lurín": (-76.87, -12.27), "Trujillo": (-79.03, -8.11),
    "Chiclayo": (-79.84, -6.77), "Cajamarca": (-78.51, -7.16), "Tarapoto": (-76.36, -6.49),
    "Piura": (-80.63, -5.19), "Huancayo": (-75.21, -12.07), "Arequipa": (-71.54, -16.40),
    "Cusco": (-71.97, -13.53), "Puno": (-70.02, -15.84), "Máncora": (-81.05, -4.10),
    # puntos de paso / agregación / distribución
    "Chachapoyas": (-77.87, -6.23), "Huaraz": (-77.53, -9.53), "Abancay": (-72.88, -13.64),
    "Ayacucho": (-74.22, -13.16), "Huancavelica": (-74.97, -12.79), "Huánuco": (-76.24, -9.93),
    "Puerto Maldonado": (-69.19, -12.59), "Moquegua": (-70.94, -17.19), "Cerro de Pasco": (-76.26, -10.68),
    "Tacna": (-70.25, -18.01), "Pucallpa": (-74.55, -8.38), "Ica": (-75.73, -14.07),
    "Moyobamba": (-76.97, -6.03), "Cañete": (-76.39, -13.08), "Huacho": (-77.61, -11.11),
}

# Red Core: 10 nodos (pizarra del docente). Obligatorios: Lima, Cajamarca, Huancayo, Puno.
CORE = ["Lima", "Trujillo", "Chiclayo", "Piura", "Cajamarca", "Tarapoto", "Huancayo", "Cusco", "Arequipa", "Puno"]
CODE = {"Lima": "LIM", "Trujillo": "TRU", "Chiclayo": "CIX", "Piura": "PIU", "Cajamarca": "CAJ", "Tarapoto": "TPP",
        "Huancayo": "HYO", "Cusco": "CUZ", "Arequipa": "AQP", "Puno": "PUN", "Lurín": "LUR", "Máncora": "MAN",
        "Ica": "ICA", "Cañete": "CAN"}
WHY = {
    "Lima": "Obligatorio. Nodo central: NOC, mayor demanda, NAP Perú y salida internacional principal en Lurín",
    "Trujillo": "Hub de la costa norte; une Lima con el norte por dos rutas (costa vía Huacho y sierra vía Huaraz)",
    "Chiclayo": "Cruce de la Panamericana y la vía Olmos–Jaén hacia el nororiente; recibe la lambda exprés desde Lima",
    "Piura": "Región muy poblada y frontera con Ecuador; respaldo de Internet por el cable SAm-1 en Máncora",
    "Cajamarca": "Obligatorio. Sierra norte y minería; ruta andina alterna entre Trujillo y Tarapoto",
    "Tarapoto": "Principal ciudad de San Martín; puerta a la Amazonía norte (Moyobamba, Chachapoyas, Yurimaguas)",
    "Huancayo": "Obligatorio. Centro andino; une Lima con la selva central (Huánuco, Pucallpa) y con el sur (Ayacucho, Cusco)",
    "Cusco": "Sur andino y turismo; acceso a Apurímac y Madre de Dios",
    "Arequipa": "Segunda ciudad del país; hub del sur (Moquegua, Tacna); NOC alterno y segundo route reflector",
    "Puno": "Obligatorio. Altiplano (3 827 m s. n. m.); frontera con Bolivia; cierra el anillo sur",
}

# Enlaces lógicos core: (A, B, km aprox., ruta física, etiqueta)
CORE_LINKS = [
    ("Lima", "Trujillo", 560, "Costa: Panamericana Norte vía Huacho–Chimbote", "a"),
    ("Lima", "Trujillo", 720, "Sierra: vía Pativilca–Huaraz–Callejón de Huaylas", "b"),
    ("Trujillo", "Chiclayo", 210, "Panamericana Norte", ""),
    ("Trujillo", "Cajamarca", 360, "Sierra: Otuzco–Huamachuco–Cajabamba", ""),
    ("Chiclayo", "Piura", 210, "Panamericana Norte", ""),
    ("Chiclayo", "Tarapoto", 690, "Olmos–Jaén–Moyobamba", ""),
    ("Cajamarca", "Tarapoto", 640, "Celendín–Chachapoyas–Moyobamba", ""),
    ("Piura", "Tarapoto", 790, "Huancabamba–Jaén–Bagua (nueva traza)", ""),
    ("Tarapoto", "Huancayo", 960, "Juanjuí–Tocache–Tingo María–Huánuco–Cerro de Pasco (punteada: ruta nueva)", ""),
    ("Lima", "Huancayo", 300, "Carretera Central (La Oroya)", "a"),
    ("Lima", "Huancayo", 410, "Cañete–Lunahuaná–Yauyos", "b"),
    ("Huancayo", "Cusco", 830, "Ayacucho–Andahuaylas–Abancay", ""),
    ("Lima", "Arequipa", 1010, "Panamericana Sur vía Cañete–Ica–Nazca", ""),
    ("Arequipa", "Cusco", 520, "Vía Juliaca–Sicuani", "a"),
    ("Arequipa", "Cusco", 490, "Vía Espinar–Yauri", "b"),
    ("Arequipa", "Puno", 520, "Moquegua–carretera Binacional–Ilave", ""),
    ("Cusco", "Puno", 390, "Sicuani–Juliaca", ""),
]
# Lambda exprés DWDM (bypass óptico en Trujillo): salto lógico directo sobre la fibra costera
EXPRESS = [("Lima", "Chiclayo", 770, "Lambda exprés por la fibra costera (bypass óptico en Trujillo)")]

RINGS = [
    ("A1 Lima–Trujillo (costa/sierra)", ["Lima", "Huacho", "Trujillo", "Huaraz"]),
    ("A2 Norte", ["Trujillo", "Chiclayo", "Tarapoto", "Cajamarca"]),
    ("A3 Norte–Frontera", ["Chiclayo", "Piura", "Tarapoto"]),
    ("A4 Centro–Oriente", ["Lima", "Trujillo", "Cajamarca", "Tarapoto", "Huánuco", "Huancayo"]),
    ("A5 Gran Sur", ["Lima", "Huancayo", "Ayacucho", "Cusco", "Arequipa", "Ica", "Cañete"]),
    ("A6 Altiplano", ["Arequipa", "Cusco", "Puno"]),
]
RING_ROLE = {
    "A1 Lima–Trujillo (costa/sierra)": "Dos rutas físicas entre Lima y Trujillo: costa y sierra",
    "A2 Norte": "Une costa norte, sierra (Cajamarca) y Amazonía (Tarapoto)",
    "A3 Norte–Frontera": "Protege Piura y la salida de Internet de Máncora",
    "A4 Centro–Oriente": "Ruta andino-amazónica alterna a la costa; atiende Huánuco y Pucallpa",
    "A5 Gran Sur": "Anillo grande: sierra central y costa sur; atiende Ayacucho, Ica y Cañete",
    "A6 Altiplano": "Sur andino con doble enlace Arequipa–Cusco",
}
HOPS = {"Lima": 0, "Trujillo": 1, "Huancayo": 1, "Arequipa": 1, "Chiclayo": 1,
        "Cajamarca": 2, "Tarapoto": 2, "Piura": 2, "Cusco": 2, "Puno": 2}
VIA = {"Chiclayo": "lambda exprés", "Cajamarca": "Trujillo", "Tarapoto": "Huancayo o Chiclayo", "Piura": "Chiclayo",
       "Cusco": "Huancayo o Arequipa", "Puno": "Arequipa"}

# Agregación: (capital, core A, core B, rutas diversas?, detalle)
AGG = [
    ("Chachapoyas", "Tarapoto", "Cajamarca", True, "Vía Pedro Ruiz–Moyobamba / vía Celendín"),
    ("Huaraz", "Lima", "Trujillo", True, "Vía Pativilca–Lima / vía Callejón–Trujillo"),
    ("Abancay", "Cusco", "Huancayo", True, "Vía Cusco / vía Andahuaylas–Ayacucho"),
    ("Arequipa", "Arequipa", "Puno", True, "Coubicado con core; 2.ª subida vía Juliaca"),
    ("Ayacucho", "Huancayo", "Cusco", True, "Vía Huanta–Huancayo / vía Andahuaylas–Cusco"),
    ("Cajamarca", "Cajamarca", "Trujillo", True, "Coubicado; 2.ª subida por Ciudad de Dios"),
    ("Cusco", "Cusco", "Puno", True, "Coubicado; 2.ª subida por Sicuani–Juliaca"),
    ("Huancavelica", "Huancayo", "Lima", True, "Vía Izcuchaca / vía Castrovirreyna–Pisco"),
    ("Huánuco", "Huancayo", "Tarapoto", True, "Vía Cerro de Pasco / vía Tingo María–Tocache"),
    ("Ica", "Lima", "Arequipa", True, "Panamericana Sur hacia el norte / hacia el sur"),
    ("Huancayo", "Huancayo", "Lima", True, "Coubicado; 2.ª subida por Yauyos–Cañete"),
    ("Trujillo", "Trujillo", "Chiclayo", True, "Coubicado; 2.ª subida a Chiclayo"),
    ("Chiclayo", "Chiclayo", "Piura", True, "Coubicado; 2.ª subida a Piura"),
    ("Lima", "Lima", "Huancayo", True, "Doble router en Lima; 2.ª subida por Carretera Central"),
    ("Puerto Maldonado", "Cusco", "Puno", False, "Comparten el tramo P. Maldonado–Mazuko (Interoceánica). SLA 99,9 %"),
    ("Moquegua", "Arequipa", "Puno", True, "Vía costera / vía Torata–Puno"),
    ("Cerro de Pasco", "Huancayo", "Lima", True, "Vía La Oroya / vía Canta"),
    ("Piura", "Piura", "Chiclayo", True, "Coubicado; 2.ª subida por Panamericana"),
    ("Puno", "Puno", "Arequipa", True, "Coubicado; 2.ª subida a Arequipa"),
    ("Moyobamba", "Tarapoto", "Chiclayo", True, "Vía Tarapoto / vía Olmos–Jaén"),
    ("Tacna", "Arequipa", "Puno", True, "Panamericana Sur / vía Tarata–Puno"),
    ("Pucallpa", "Huancayo", "Tarapoto", False, "Comparten el tramo Pucallpa–Tingo María. SLA 99,9 %"),
]

# Puntos de paso (lon, lat) de las rutas físicas
WAY = {
    "Huacho": (-77.61, -11.11), "Pativilca": (-77.78, -10.70), "Chimbote": (-78.58, -9.07), "Conococha": (-77.28, -10.12),
    "Caraz": (-77.81, -9.05), "Chuquicara": (-78.21, -8.63), "Otuzco": (-78.57, -7.90), "Huamachuco": (-78.05, -7.81),
    "Cajabamba": (-78.05, -7.62), "Mórrope": (-79.97, -6.54), "Olmos": (-79.75, -5.99), "Jaén": (-78.81, -5.71),
    "Bagua Grande": (-78.44, -5.76), "Pedro Ruiz": (-77.98, -5.94), "Celendín": (-78.15, -6.87), "Huancabamba": (-79.45, -5.24),
    "Juanjuí": (-76.69, -7.18), "Tocache": (-76.51, -8.19), "Tingo María": (-75.99, -9.30), "La Oroya": (-75.92, -11.52),
    "Jauja": (-75.50, -11.78), "Lunahuaná": (-76.14, -12.96), "Yauyos": (-75.91, -12.46), "Huanta": (-74.25, -12.94),
    "Andahuaylas": (-73.39, -13.66), "Nazca": (-74.94, -14.83), "Camaná": (-72.71, -16.62), "Juliaca": (-70.13, -15.50),
    "Sicuani": (-71.23, -14.27), "Yauri": (-71.43, -14.79), "Ilave": (-69.64, -16.09), "Mazocruz": (-69.72, -16.74),
    "Urcos": (-71.62, -13.69), "Mazuko": (-70.37, -13.10), "Macusani": (-70.43, -14.07), "Aguaytía": (-75.24, -9.04),
    "Ciudad de Dios": (-79.32, -7.32),
}
# Ruta física (secuencia de ciudades) de cada enlace core; mismo orden que CORE_LINKS
ROUTE = [
    ["Lima", "Huacho", "Pativilca", "Chimbote", "Trujillo"],
    ["Lima", "Huacho", "Pativilca", "Conococha", "Huaraz", "Caraz", "Chuquicara", "Trujillo"],
    ["Trujillo", "Ciudad de Dios", "Chiclayo"],
    ["Trujillo", "Otuzco", "Huamachuco", "Cajabamba", "Cajamarca"],
    ["Chiclayo", "Mórrope", "Piura"],
    ["Chiclayo", "Olmos", "Jaén", "Bagua Grande", "Pedro Ruiz", "Moyobamba", "Tarapoto"],
    ["Cajamarca", "Celendín", "Chachapoyas", "Pedro Ruiz", "Moyobamba", "Tarapoto"],
    ["Piura", "Huancabamba", "Jaén", "Bagua Grande", "Pedro Ruiz", "Moyobamba", "Tarapoto"],
    ["Tarapoto", "Juanjuí", "Tocache", "Tingo María", "Huánuco", "Cerro de Pasco", "La Oroya", "Jauja", "Huancayo"],
    ["Lima", "La Oroya", "Jauja", "Huancayo"],
    ["Lima", "Cañete", "Lunahuaná", "Yauyos", "Huancayo"],
    ["Huancayo", "Huanta", "Ayacucho", "Andahuaylas", "Abancay", "Cusco"],
    ["Lima", "Cañete", "Ica", "Nazca", "Camaná", "Arequipa"],
    ["Arequipa", "Juliaca", "Sicuani", "Cusco"],
    ["Arequipa", "Yauri", "Cusco"],
    ["Arequipa", "Moquegua", "Mazocruz", "Ilave", "Puno"],
    ["Cusco", "Sicuani", "Juliaca", "Puno"],
]
EXPRESS_ROUTE = [["Lima", "Huacho", "Pativilca", "Chimbote", "Trujillo", "Ciudad de Dios", "Chiclayo"]]
# Rutas de agregación con tramo compartido conocido (el resto: tramo directo propio)
AGG_ROUTE = {
    ("Puerto Maldonado", "Cusco"): ["Puerto Maldonado", "Mazuko", "Urcos", "Cusco"],
    ("Puerto Maldonado", "Puno"): ["Puerto Maldonado", "Mazuko", "Macusani", "Juliaca", "Puno"],
    ("Pucallpa", "Huancayo"): ["Pucallpa", "Aguaytía", "Tingo María", "Huánuco", "Cerro de Pasco", "La Oroya", "Jauja", "Huancayo"],
    ("Pucallpa", "Tarapoto"): ["Pucallpa", "Aguaytía", "Tingo María", "Tocache", "Juanjuí", "Tarapoto"],
}
