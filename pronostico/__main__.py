import argparse
import sys
from datetime import datetime
from pathlib import Path

from .combinar import combinar
from .fuentes import FUENTES, POR_DEFECTO
from .modelo import ZONA, cargar_ciudades
from .pagina import generar

RAIZ = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(prog="pronostico")
    parser.add_argument("--fuentes", nargs="+", default=POR_DEFECTO, choices=sorted(FUENTES))
    parser.add_argument("--ciudades", type=Path, default=RAIZ / "config" / "ciudades.json")
    parser.add_argument("--salida", type=Path, default=RAIZ / "salida" / "index.html")
    args = parser.parse_args()

    ahora = datetime.now(ZONA)
    fuentes = {n: FUENTES[n]() for n in args.fuentes}
    resultados = []
    for ciudad in cargar_ciudades(args.ciudades):
        datos, fallidas = [], []
        for fuente in fuentes.values():
            try:
                datos.append(fuente.obtener(ciudad, ahora))
            except Exception as e:
                print(f"AVISO {fuente.nombre} / {ciudad.nombre}: {e}", file=sys.stderr)
                fallidas.append(fuente.nombre)
        resultados.append(combinar(ciudad, datos, ahora, fallidas))

    if not any(r.dias for r in resultados):
        print("ERROR: ninguna fuente entregó datos", file=sys.stderr)
        return 1

    prueba = all(n.startswith("demo") for n in args.fuentes)
    nombres = [f.nombre for f in fuentes.values()]
    atribuciones = list(dict.fromkeys(f.atribucion for f in fuentes.values() if f.atribucion))
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(generar(resultados, nombres, atribuciones, ahora, prueba), encoding="utf-8")
    print(f"OK {args.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
