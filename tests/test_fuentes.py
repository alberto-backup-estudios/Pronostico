from datetime import date, datetime

from pronostico.fuentes import met_norway, open_meteo
from pronostico.modelo import ZONA, Ciudad

CIUDAD = Ciudad("santiago", "Santiago", -33.45, -70.67)


def test_open_meteo_interpreta_diario_y_horario():
    datos = {
        "daily": {"time": ["2026-12-09"], "weather_code": [61], "temperature_2m_max": [28.0],
                  "temperature_2m_min": [14.0], "precipitation_probability_max": [None],
                  "precipitation_sum": [1.2], "wind_speed_10m_max": [20.0]},
        "hourly": {"time": ["2026-12-09T15:00"], "temperature_2m": [27.5], "precipitation_probability": [10],
                   "precipitation": [0.0], "wind_speed_10m": [12.0], "weather_code": [2]},
    }
    p = open_meteo.interpretar("GFS", CIUDAD, datos)
    assert p.dias[0].fecha == date(2026, 12, 9)
    assert p.dias[0].condicion == "parcial"
    assert p.dias[0].prob_lluvia is None
    assert p.horas[0].momento == datetime(2026, 12, 9, 15, tzinfo=ZONA)
    assert p.horas[0].condicion == "parcial"


def test_codigos_wmo():
    assert [open_meteo.condicion_wmo(c) for c in (0, 1, 3, 45, 55, 75, 81, 96, None)] == [
        "despejado", "parcial", "nublado", "niebla", "lluvia", "nieve", "lluvia", "tormenta", None]


def test_simbolos_met():
    assert [met_norway.condicion_simbolo(s) for s in (
        "clearsky_day", "fair_night", "cloudy", "fog", "lightrainshowers_day",
        "heavysleet", "rainandthunder", None)] == [
        "despejado", "parcial", "nublado", "niebla", "lluvia", "nieve", "tormenta", None]


def _paso(hora_utc, temp, viento, uno=None, seis=None):
    data = {"instant": {"details": {"air_temperature": temp, "wind_speed": viento}}}
    if uno:
        data["next_1_hours"] = {"summary": {"symbol_code": uno[0]}, "details": {"precipitation_amount": uno[1]}}
    if seis:
        data["next_6_hours"] = {"summary": {"symbol_code": seis[0]},
                                "details": {"precipitation_amount": seis[1],
                                            "air_temperature_max": seis[2], "air_temperature_min": seis[3]}}
    return {"time": hora_utc, "data": data}


def test_met_norway_horas_locales_y_resumen_diario():
    serie = [
        _paso("2026-12-09T03:00:00Z", 15.0, 1.0, seis=("cloudy", 0.2, 16.0, 14.0)),
        _paso("2026-12-09T15:00:00Z", 20.0, 5.0, uno=("rain", 0.5), seis=("rain", 9.9, 30.0, 1.0)),
        _paso("2026-12-09T16:00:00Z", 22.0, 10.0, uno=("rain", 1.0), seis=("rain", 9.9, 30.0, 1.0)),
        _paso("2026-12-09T17:00:00Z", 21.0, 2.0, seis=("cloudy", 0.0, 24.0, 17.0)),
        _paso("2026-12-09T23:00:00Z", 18.0, 2.0),
    ]
    p = met_norway.interpretar("MET Norway", CIUDAD, {"properties": {"timeseries": serie}})
    assert [h.momento.hour for h in p.horas] == [12, 13]
    assert p.horas[0].viento_kmh == 18.0
    d = p.dias[0]
    assert d.fecha == date(2026, 12, 9)
    # Los pasos horarios no usan el máximo/mínimo de 6 h; los de 6 h sí.
    assert (d.temp_min, d.temp_max) == (14.0, 24.0)
    assert d.lluvia_mm == 1.7
    assert d.viento_kmh == 36.0
    assert d.condicion == "lluvia"


def test_met_norway_descarta_el_primer_dia_incompleto():
    serie = [
        _paso("2026-12-09T15:00:00Z", 26.0, 3.0, uno=("clearsky_day", 0.0)),
        _paso("2026-12-09T16:00:00Z", 27.0, 3.0, uno=("clearsky_day", 0.0)),
        _paso("2026-12-10T03:00:00Z", 15.0, 1.0, seis=("cloudy", 0.0, 16.0, 14.0)),
    ]
    p = met_norway.interpretar("MET Norway", CIUDAD, {"properties": {"timeseries": serie}})
    assert [d.fecha for d in p.dias] == [date(2026, 12, 10)]
    assert len(p.horas) == 2


def test_open_meteo_condicion_del_dia_sale_de_las_horas_diurnas():
    horas = [f"2026-12-09T{h:02d}:00" for h in range(24)]
    codigos = [61 if h < 8 else 0 for h in range(24)]
    datos = {
        "daily": {"time": ["2026-12-09"], "weather_code": [61], "temperature_2m_max": [28.0],
                  "temperature_2m_min": [14.0], "precipitation_probability_max": [40],
                  "precipitation_sum": [2.0], "wind_speed_10m_max": [20.0]},
        "hourly": {"time": horas, "temperature_2m": [20.0] * 24, "precipitation_probability": [0] * 24,
                   "precipitation": [0.0] * 24, "wind_speed_10m": [5.0] * 24, "weather_code": codigos},
    }
    assert open_meteo.interpretar("GFS", CIUDAD, datos).dias[0].condicion == "despejado"
