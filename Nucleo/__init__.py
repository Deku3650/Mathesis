"""Paquete núcleo de Mathesis: parser seguro, límites de tiempo, sanitización LaTeX y persistencia JSON."""
from nucleo.persistencia import construir_reporte_markdown, exportar_inventario_json, importar_inventario_json
from nucleo.seguridad import (
    _SAFE_GLOBALS,
    _TRANSFORMACIONES_ESTANDAR,
    calcular_con_limite,
    evaluar_numerico,
    latex_identificador,
    parse_seguro,
    parsear_base_matricial,
)

__all__ = [
    "_SAFE_GLOBALS",
    "_TRANSFORMACIONES_ESTANDAR",
    "parse_seguro",
    "evaluar_numerico",
    "calcular_con_limite",
    "parsear_base_matricial",
    "latex_identificador",
    "exportar_inventario_json",
    "importar_inventario_json",
    "construir_reporte_markdown",
]
