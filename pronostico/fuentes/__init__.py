from .demo import Demo
from .met_norway import MetNorway
from .open_meteo import OpenMeteo

FUENTES = {
    "ecmwf": lambda: OpenMeteo("ECMWF", "ecmwf_ifs025"),
    "gfs": lambda: OpenMeteo("GFS", "gfs_seamless"),
    "icon": lambda: OpenMeteo("ICON", "icon_seamless"),
    "met-norway": MetNorway,
    "demo-a": lambda: Demo("demo-a", sesgo=0.0),
    "demo-b": lambda: Demo("demo-b", sesgo=1.5),
    "demo-c": lambda: Demo("demo-c", sesgo=-1.0),
}

POR_DEFECTO = ["ecmwf", "gfs", "icon", "met-norway"]
