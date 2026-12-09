from dataclasses import dataclass, fields
from datetime import date, datetime, timedelta
from statistics import mean

from .condiciones import condicion_dominante
from .modelo import Ciudad, Dia, Hora, PronosticoFuente

DIAS = 7
HORAS = 24


@dataclass
class DiaCombinado:
    dia: Dia
    fuentes: list[str]
    dispersion: float | None


@dataclass
class HoraCombinada:
    hora: Hora
    fuentes: list[str]
    dispersion: float | None


@dataclass
class PronosticoCombinado:
    ciudad: Ciudad
    dias: list[DiaCombinado]
    horas: list[HoraCombinada]
    fuentes_fallidas: list[str]


def _promedio(valores):
    valores = [v for v in valores if v is not None]
    return round(mean(valores), 1) if valores else None


def _dispersion(valores):
    valores = [v for v in valores if v is not None]
    return round(max(valores) - min(valores), 1) if len(valores) > 1 else None


def _fusionar(registros, clase, clave, nombre_clave, campo_dispersion):
    datos = {nombre_clave: clave}
    for f in fields(clase):
        if f.name == nombre_clave:
            continue
        valores = [getattr(r, f.name) for r in registros]
        datos[f.name] = condicion_dominante(valores) if f.name == "condicion" else _promedio(valores)
    return clase(**datos), _dispersion([getattr(r, campo_dispersion) for r in registros])


def _hora_exacta(momento: datetime) -> datetime:
    return momento.replace(minute=0, second=0, microsecond=0)


def combinar(ciudad: Ciudad, pronosticos: list[PronosticoFuente], ahora: datetime,
             fuentes_fallidas: list[str] | None = None) -> PronosticoCombinado:
    hoy = ahora.date()
    fechas = [hoy + timedelta(days=i) for i in range(DIAS)]
    inicio = _hora_exacta(ahora)
    momentos = [inicio + timedelta(hours=i) for i in range(HORAS)]

    por_fecha: dict[date, list[tuple[str, Dia]]] = {f: [] for f in fechas}
    por_hora: dict[datetime, list[tuple[str, Hora]]] = {m: [] for m in momentos}
    for p in pronosticos:
        for d in p.dias:
            if d.fecha in por_fecha:
                por_fecha[d.fecha].append((p.fuente, d))
        for h in p.horas:
            m = _hora_exacta(h.momento)
            if m in por_hora:
                por_hora[m].append((p.fuente, h))

    dias = []
    for f in fechas:
        if not por_fecha[f]:
            continue
        dia, disp = _fusionar([d for _, d in por_fecha[f]], Dia, f, "fecha", "temp_max")
        dias.append(DiaCombinado(dia, [n for n, _ in por_fecha[f]], disp))

    horas = []
    for m in momentos:
        if not por_hora[m]:
            continue
        hora, disp = _fusionar([h for _, h in por_hora[m]], Hora, m, "momento", "temp")
        horas.append(HoraCombinada(hora, [n for n, _ in por_hora[m]], disp))

    return PronosticoCombinado(ciudad, dias, horas, fuentes_fallidas or [])
