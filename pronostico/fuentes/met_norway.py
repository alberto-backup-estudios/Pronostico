from collections import defaultdict
from datetime import date, datetime, timedelta

from ..condiciones import HORAS_DIURNAS, condicion_dominante
from ..modelo import ZONA, Ciudad, Dia, Hora, PronosticoFuente
from .http import obtener_json

URL = "https://api.met.no/weatherapi/locationforecast/2.0/complete"
ATRIBUCION = ("MET Norway (CC BY 4.0)", "https://api.met.no/")


def condicion_simbolo(simbolo: str | None) -> str | None:
    if not simbolo:
        return None
    s = simbolo.split("_")[0]
    if "thunder" in s:
        return "tormenta"
    if "snow" in s or "sleet" in s:
        return "nieve"
    if "rain" in s:
        return "lluvia"
    if s == "fog":
        return "niebla"
    if s == "cloudy":
        return "nublado"
    if s in ("fair", "partlycloudy"):
        return "parcial"
    if s == "clearsky":
        return "despejado"
    return None


def _kmh(ms):
    return None if ms is None else round(ms * 3.6, 1)


class MetNorway:
    nombre = "MET Norway"
    atribucion = ATRIBUCION

    def obtener(self, ciudad: Ciudad, ahora: datetime) -> PronosticoFuente:
        # La API exige como máximo 4 decimales en las coordenadas.
        datos = obtener_json(URL, {"lat": round(ciudad.lat, 4), "lon": round(ciudad.lon, 4)})
        return interpretar(self.nombre, ciudad, datos)


def interpretar(nombre: str, ciudad: Ciudad, datos: dict) -> PronosticoFuente:
    resultado = PronosticoFuente(nombre, ciudad)
    serie = [(datetime.fromisoformat(t["time"].replace("Z", "+00:00")).astimezone(ZONA), t["data"])
             for t in datos["properties"]["timeseries"]]

    temps: dict[date, list[float]] = defaultdict(list)
    lluvia: dict[date, float] = defaultdict(float)
    viento: dict[date, list[float]] = defaultdict(list)
    simbolos: dict[date, list[str]] = defaultdict(list)

    for i, (momento, d) in enumerate(serie):
        dia = momento.date()
        instante = d["instant"]["details"]
        if "air_temperature" in instante:
            temps[dia].append(instante["air_temperature"])
        if "wind_speed" in instante:
            viento[dia].append(instante["wind_speed"])

        paso = serie[i + 1][0] - momento if i + 1 < len(serie) else timedelta(hours=6)
        bloque = d.get("next_1_hours") if paso <= timedelta(hours=1) else d.get("next_6_hours")
        if bloque:
            lluvia[dia] += bloque.get("details", {}).get("precipitation_amount", 0.0)
            if paso > timedelta(hours=1):
                # En el tramo cada 6 h, los instantes no capturan el máximo de la tarde.
                seis = bloque.get("details", {})
                temps[dia] += [seis[k] for k in ("air_temperature_max", "air_temperature_min") if k in seis]
            if momento.hour in HORAS_DIURNAS:
                simbolos[dia].append(condicion_simbolo(bloque["summary"]["symbol_code"]))

        uno = d.get("next_1_hours")
        if uno:
            resultado.horas.append(Hora(
                momento=momento,
                temp=instante.get("air_temperature"),
                prob_lluvia=uno.get("details", {}).get("probability_of_precipitation"),
                lluvia_mm=uno.get("details", {}).get("precipitation_amount"),
                viento_kmh=_kmh(instante.get("wind_speed")),
                condicion=condicion_simbolo(uno["summary"]["symbol_code"]),
            ))

    # La serie parte en la hora actual: el primer día queda incompleto y sesgaría mínima y máxima.
    completos = sorted(temps)[1:] if serie and serie[0][0].hour > 0 else sorted(temps)
    for dia in completos:
        resultado.dias.append(Dia(
            fecha=dia,
            temp_min=min(temps[dia]),
            temp_max=max(temps[dia]),
            lluvia_mm=round(lluvia[dia], 1),
            viento_kmh=_kmh(max(viento[dia])) if viento[dia] else None,
            condicion=condicion_dominante(simbolos[dia]),
        ))
    return resultado
