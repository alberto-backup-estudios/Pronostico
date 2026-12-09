import math
import random
from datetime import datetime, timedelta

from ..modelo import CONDICIONES, Ciudad, Dia, Hora, PronosticoFuente


class Demo:
    """Datos de prueba deterministas, para desarrollar sin claves de API."""

    atribucion = None

    def __init__(self, nombre: str, sesgo: float):
        self.nombre = nombre
        self.sesgo = sesgo

    def obtener(self, ciudad: Ciudad, ahora: datetime) -> PronosticoFuente:
        base = 22 + (ciudad.lat + 33) * 0.6
        resultado = PronosticoFuente(self.nombre, ciudad)
        for i in range(7):
            fecha = ahora.date() + timedelta(days=i)
            r = random.Random(f"{self.nombre}{ciudad.id}{fecha}")
            tmax = base + r.uniform(-3, 3) + self.sesgo
            prob = r.choice([0, 0, 10, 20, 40, 70, 90])
            resultado.dias.append(Dia(
                fecha=fecha,
                temp_min=round(tmax - r.uniform(9, 14), 1),
                temp_max=round(tmax, 1),
                prob_lluvia=prob,
                lluvia_mm=round(prob / 10 * r.uniform(0, 1.5), 1),
                viento_kmh=round(r.uniform(5, 30), 1),
                condicion=_condicion(prob, r),
            ))
        inicio = ahora.replace(minute=0, second=0, microsecond=0)
        for i in range(24):
            momento = inicio + timedelta(hours=i)
            r = random.Random(f"{self.nombre}{ciudad.id}{momento}")
            ciclo = -math.cos((momento.hour - 3) / 24 * 2 * math.pi)
            prob = r.choice([0, 0, 0, 10, 30, 60])
            resultado.horas.append(Hora(
                momento=momento,
                temp=round(base - 6 + 6 * ciclo + self.sesgo + r.uniform(-1, 1), 1),
                prob_lluvia=prob,
                lluvia_mm=round(prob / 30 * r.uniform(0, 1), 1),
                viento_kmh=round(r.uniform(3, 25), 1),
                condicion=_condicion(prob, r),
            ))
        return resultado


def _condicion(prob: float, r: random.Random) -> str:
    if prob >= 60:
        return r.choice(["lluvia", "lluvia", "tormenta"])
    if prob >= 30:
        return "nublado"
    return r.choice(CONDICIONES[:3])
