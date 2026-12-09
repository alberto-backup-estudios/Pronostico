from datetime import datetime, timedelta

from pronostico.combinar import combinar
from pronostico.modelo import ZONA, Ciudad, Dia, Hora, PronosticoFuente

CIUDAD = Ciudad("santiago", "Santiago", -33.45, -70.67)
AHORA = datetime(2026, 12, 9, 14, 37, tzinfo=ZONA)


def _fuente(nombre, tmax, condicion, prob=None, horas=()):
    return PronosticoFuente(
        nombre, CIUDAD,
        dias=[Dia(AHORA.date(), temp_min=10, temp_max=tmax, prob_lluvia=prob, condicion=condicion)],
        horas=list(horas),
    )


def test_promedia_y_mide_dispersion():
    r = combinar(CIUDAD, [_fuente("a", 28, "despejado", 0), _fuente("b", 30, "despejado", 20),
                          _fuente("c", 32, "parcial", None)], AHORA)
    d = r.dias[0]
    assert d.dia.temp_max == 30
    assert d.dia.prob_lluvia == 10
    assert d.dispersion == 4
    assert d.fuentes == ["a", "b", "c"]
    assert d.dia.condicion == "despejado"


def test_empate_de_condicion_gana_la_mas_severa():
    r = combinar(CIUDAD, [_fuente("a", 20, "despejado"), _fuente("b", 20, "lluvia")], AHORA)
    assert r.dias[0].dia.condicion == "lluvia"


def test_tolera_fuente_sin_datos_y_una_sola_fuente_sin_dispersion():
    r = combinar(CIUDAD, [_fuente("a", 25, "nublado"), PronosticoFuente("b", CIUDAD)], AHORA, ["c"])
    assert r.dias[0].fuentes == ["a"]
    assert r.dias[0].dispersion is None
    assert r.fuentes_fallidas == ["c"]


def test_horas_se_alinean_y_limitan_a_24():
    inicio = AHORA.replace(minute=0)
    a = [Hora(inicio + timedelta(hours=i), temp=10) for i in range(30)]
    b = [Hora(inicio + timedelta(hours=i, minutes=30), temp=14) for i in range(30)]
    r = combinar(CIUDAD, [_fuente("a", 20, None, horas=a), _fuente("b", 20, None, horas=b)], AHORA)
    assert len(r.horas) == 24
    assert r.horas[0].hora.momento == inicio
    assert r.horas[0].hora.temp == 12
    assert r.horas[0].dispersion == 4


def test_ignora_dias_fuera_de_la_semana():
    f = _fuente("a", 20, None)
    f.dias.append(Dia(AHORA.date() + timedelta(days=7), temp_max=99))
    f.dias.append(Dia(AHORA.date() - timedelta(days=1), temp_max=99))
    r = combinar(CIUDAD, [f], AHORA)
    assert [d.dia.fecha for d in r.dias] == [AHORA.date()]
