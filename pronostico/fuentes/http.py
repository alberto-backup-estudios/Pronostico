import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

USER_AGENT = "Pronostico/0.1 https://github.com/alberto-backup-estudios/Pronostico"


def obtener_json(url: str, params: dict) -> dict:
    pedido = Request(f"{url}?{urlencode(params)}", headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(pedido, timeout=20) as r:
            return json.load(r)
    except HTTPError as e:
        # Solo el host en el mensaje: los logs del workflow son públicos.
        raise RuntimeError(f"HTTP {e.code} de {urlsplit(url).hostname}") from None
    except URLError as e:
        raise RuntimeError(f"sin conexión con {urlsplit(url).hostname}: {e.reason}") from None
