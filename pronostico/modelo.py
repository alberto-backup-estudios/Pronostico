import json
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ZONA = ZoneInfo("America/Santiago")

CONDICIONES = ("despejado", "parcial", "nublado", "niebla", "lluvia", "tormenta", "nieve")


@dataclass(frozen=True)
class Ciudad:
    id: str
    nombre: str
    lat: float
    lon: float


@dataclass
class Hora:
    momento: datetime
    temp: float | None = None
    prob_lluvia: float | None = None
    lluvia_mm: float | None = None
    viento_kmh: float | None = None
    condicion: str | None = None


@dataclass
class Dia:
    fecha: date
    temp_min: float | None = None
    temp_max: float | None = None
    prob_lluvia: float | None = None
    lluvia_mm: float | None = None
    viento_kmh: float | None = None
    condicion: str | None = None


@dataclass
class PronosticoFuente:
    fuente: str
    ciudad: Ciudad
    dias: list[Dia] = field(default_factory=list)
    horas: list[Hora] = field(default_factory=list)


def cargar_ciudades(ruta: Path) -> list[Ciudad]:
    return [Ciudad(**c) for c in json.loads(ruta.read_text(encoding="utf-8"))]
