from collections import Counter

from .modelo import CONDICIONES

# El estado del día se decide con las horas de luz: un chubasco de madrugada no hace "día de lluvia".
HORAS_DIURNAS = range(8, 21)


def condicion_dominante(valores):
    valores = [v for v in valores if v in CONDICIONES]
    if not valores:
        return None
    conteo = Counter(valores)
    tope = max(conteo.values())
    # Empate: gana la condición más severa, para no prometer buen tiempo con una fuente en contra.
    return max((c for c, n in conteo.items() if n == tope), key=CONDICIONES.index)
