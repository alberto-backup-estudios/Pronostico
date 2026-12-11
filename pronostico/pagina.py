from datetime import datetime
from html import escape

from .combinar import PronosticoCombinado

DIAS_SEMANA = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
ICONOS = {
    "despejado": "☀️", "parcial": "⛅", "nublado": "☁️", "niebla": "🌫️",
    "lluvia": "🌧️", "tormenta": "⛈️", "nieve": "❄️",
}

CSS = """
:root { --fondo:#f6f7f9; --tarjeta:#fff; --texto:#1d232b; --tenue:#5f6b7a; --borde:#dde2e8; --acento:#1f6feb; --aviso:#fff4d6; }
@media (prefers-color-scheme: dark) {
  :root { --fondo:#0f1318; --tarjeta:#171c23; --texto:#e6eaf0; --tenue:#9aa6b4; --borde:#2a323d; --acento:#58a6ff; --aviso:#3a2f12; }
}
* { box-sizing:border-box; }
body { margin:0; font-family:system-ui,-apple-system,"Segoe UI",sans-serif; background:var(--fondo); color:var(--texto); }
header { padding:20px 24px 8px; display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap; }
.actualizar { text-decoration:none; color:var(--acento); border:1px solid var(--acento); border-radius:8px; padding:6px 14px; background:var(--tarjeta); font-size:.9rem; white-space:nowrap; }
.actualizar:hover { background:var(--acento); color:var(--tarjeta); }
h1 { margin:0; font-size:1.5rem; }
.meta { color:var(--tenue); font-size:.9rem; margin-top:4px; }
.prueba { background:var(--aviso); padding:10px 24px; font-weight:600; }
nav { display:flex; gap:8px; flex-wrap:wrap; padding:12px 24px; }
nav a { text-decoration:none; color:var(--acento); border:1px solid var(--borde); border-radius:999px; padding:4px 12px; background:var(--tarjeta); }
section { background:var(--tarjeta); border:1px solid var(--borde); border-radius:12px; margin:16px 24px; padding:16px 20px; }
h2 { margin:0 0 12px; font-size:1.25rem; }
h3 { margin:16px 0 8px; font-size:1rem; color:var(--tenue); font-weight:600; }
.tabla { overflow-x:auto; }
table { border-collapse:collapse; font-variant-numeric:tabular-nums; }
th, td { padding:6px 10px; text-align:center; white-space:nowrap; border-bottom:1px solid var(--borde); }
th { color:var(--tenue); font-weight:500; font-size:.85rem; }
td.etiqueta, th.etiqueta { text-align:left; color:var(--tenue); position:sticky; left:0; background:var(--tarjeta); }
.icono { font-size:1.4rem; }
.max { font-weight:600; }
.disp { color:var(--tenue); font-size:.8rem; }
.falla { color:#c0392b; font-size:.85rem; }
footer a { color:var(--acento); }
footer { color:var(--tenue); font-size:.8rem; padding:8px 24px 24px; }
"""


def _num(valor, unidad="", decimales=0):
    return "–" if valor is None else f"{valor:.{decimales}f}{unidad}"


def _icono(condicion):
    return f'<span class="icono" title="{escape(condicion or "sin dato")}">{ICONOS.get(condicion, "–")}</span>'


def _fila(etiqueta, celdas):
    return f'<tr><td class="etiqueta">{etiqueta}</td>{"".join(f"<td>{c}</td>" for c in celdas)}</tr>'


def _seccion(p: PronosticoCombinado) -> str:
    dias = p.dias
    cab_dias = "".join(f"<th>{DIAS_SEMANA[d.dia.fecha.weekday()]} {d.dia.fecha.day}</th>" for d in dias)
    semana = [
        _fila("", [_icono(d.dia.condicion) for d in dias]),
        _fila("Máx", [f'<span class="max">{_num(d.dia.temp_max, "°")}</span>' for d in dias]),
        _fila("Mín", [_num(d.dia.temp_min, "°") for d in dias]),
        _fila("Lluvia", [_num(d.dia.prob_lluvia, "%") for d in dias]),
        _fila("mm", [_num(d.dia.lluvia_mm, "", 1) for d in dias]),
        _fila("Viento", [_num(d.dia.viento_kmh, " km/h") for d in dias]),
        _fila("Diferencia máx.", [f'<span class="disp">{_num(d.dispersion, "°", 1)}</span>' for d in dias]),
        _fila("Fuentes", [f'<span class="disp">{len(d.fuentes)}</span>' for d in dias]),
    ]
    horas = p.horas
    cab_horas = "".join(f"<th>{h.hora.momento:%H}h</th>" for h in horas)
    detalle = [
        _fila("", [_icono(h.hora.condicion) for h in horas]),
        _fila("Temp.", [f'<span class="max">{_num(h.hora.temp, "°")}</span>' for h in horas]),
        _fila("Lluvia", [_num(h.hora.prob_lluvia, "%") for h in horas]),
        _fila("mm", [_num(h.hora.lluvia_mm, "", 1) for h in horas]),
        _fila("Viento", [_num(h.hora.viento_kmh, " km/h") for h in horas]),
        _fila("Fuentes", [f'<span class="disp">{len(h.fuentes)}</span>' for h in horas]),
    ]
    falla = ""
    if p.fuentes_fallidas:
        falla = f'<p class="falla">Sin datos de: {escape(", ".join(p.fuentes_fallidas))}</p>'
    return f"""
<section id="{escape(p.ciudad.id)}">
  <h2>{escape(p.ciudad.nombre)}</h2>{falla}
  <h3>Próximos 7 días</h3>
  <div class="tabla"><table><tr><th class="etiqueta"></th>{cab_dias}</tr>{"".join(semana)}</table></div>
  <h3>Próximas 24 horas</h3>
  <div class="tabla"><table><tr><th class="etiqueta"></th>{cab_horas}</tr>{"".join(detalle)}</table></div>
</section>"""


def generar(pronosticos: list[PronosticoCombinado], fuentes: list[str], atribuciones: list[tuple[str, str]],
            ahora: datetime, prueba: bool) -> str:
    creditos = " · ".join(f'<a href="{escape(u)}">{escape(t)}</a>' for t, u in atribuciones)
    nav = "".join(f'<a href="#{escape(p.ciudad.id)}">{escape(p.ciudad.nombre)}</a>' for p in pronosticos)
    aviso = '<div class="prueba">DATOS DE PRUEBA: no es un pronóstico real.</div>' if prueba else ""
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pronóstico combinado</title>
<style>{CSS}</style>
</head>
<body>
{aviso}
<header>
  <div>
    <h1>Pronóstico combinado</h1>
    <div class="meta">Actualizado {ahora:%d-%m-%Y %H:%M} (hora de Chile) · Fuentes: {escape(", ".join(fuentes))}</div>
  </div>
  <a class="actualizar" href="./" title="Carga la última versión publicada (se genera cada 3 horas)"
     onclick="location.replace(location.pathname + '?t=' + Date.now() + location.hash); return false;">⟳ Actualizar</a>
</header>
<nav>{nav}</nav>
{"".join(_seccion(p) for p in pronosticos)}
<footer>Promedio de las fuentes disponibles. Condición: la más repetida (en empate, la más severa). "Diferencia máx." es la distancia entre la máxima más alta y la más baja de las fuentes.<br>Datos: {creditos}</footer>
</body>
</html>
"""
