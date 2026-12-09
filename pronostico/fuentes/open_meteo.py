from collections import defaultdict
from datetime import date, datetime

from ..condiciones import HORAS_DIURNAS, condicion_dominante
from ..modelo import ZONA, Ciudad, Dia, Hora, PronosticoFuente
from .http import obtener_json

URL = "https://api.open-meteo.com/v1/forecast"
ATRIBUCION = ("Open-Meteo (CC BY 4.0)", "https://open-meteo.com/")

DIARIO = ["weather_code", "temperature_2m_max", "temperature_2m_min",
          "precipitation_probability_max", "precipitation_sum", "wind_speed_10m_max"]
HORARIO = ["temperature_2m", "precipitation_probability", "precipitation", "wind_speed_10m", "weather_code"]


def condicion_wmo(codigo: int | None) -> str | None:
    if codigo is None:
        return None
    if codigo == 0:
        return "despejado"
    if codigo in (1, 2):
        return "parcial"
    if codigo == 3:
        return "nublado"
    if codigo in (45, 48):
        return "niebla"
    if 71 <= codigo <= 77 or codigo in (85, 86):
        return "nieve"
    if codigo >= 95:
        return "tormenta"
    if 51 <= codigo <= 67 or 80 <= codigo <= 82:
        return "lluvia"
    return None


class OpenMeteo:
    def __init__(self, nombre: str, modelo: str):
        self.nombre = nombre
        self.modelo = modelo
        self.atribucion = ATRIBUCION

    def obtener(self, ciudad: Ciudad, ahora: datetime) -> PronosticoFuente:
        datos = obtener_json(URL, {
            "latitude": ciudad.lat, "longitude": ciudad.lon, "models": self.modelo,
            "timezone": "America/Santiago", "forecast_days": 8,
            "daily": ",".join(DIARIO), "hourly": ",".join(HORARIO),
        })
        return interpretar(self.nombre, ciudad, datos)


def interpretar(nombre: str, ciudad: Ciudad, datos: dict) -> PronosticoFuente:
    resultado = PronosticoFuente(nombre, ciudad)
    h = datos["hourly"]
    for i, momento in enumerate(h["time"]):
        resultado.horas.append(Hora(
            momento=datetime.fromisoformat(momento).replace(tzinfo=ZONA),
            temp=h["temperature_2m"][i],
            prob_lluvia=h["precipitation_probability"][i],
            lluvia_mm=h["precipitation"][i],
            viento_kmh=h["wind_speed_10m"][i],
            condicion=condicion_wmo(h["weather_code"][i]),
        ))
    diurnas = defaultdict(list)
    for hora in resultado.horas:
        if hora.momento.hour in HORAS_DIURNAS:
            diurnas[hora.momento.date()].append(hora.condicion)

    d = datos["daily"]
    for i, fecha in enumerate(d["time"]):
        fecha = date.fromisoformat(fecha)
        resultado.dias.append(Dia(
            fecha=fecha,
            temp_min=d["temperature_2m_min"][i],
            temp_max=d["temperature_2m_max"][i],
            prob_lluvia=d["precipitation_probability_max"][i],
            lluvia_mm=d["precipitation_sum"][i],
            viento_kmh=d["wind_speed_10m_max"][i],
            condicion=condicion_dominante(diurnas[fecha]) or condicion_wmo(d["weather_code"][i]),
        ))
    return resultado
