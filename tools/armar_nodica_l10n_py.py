"""Genera el add-on nodica_l10n_py a partir de los módulos de OCA l10n-paraguay de este mismo repo (rama 20.0).

Junta en un solo add-on, que depende solo de módulos de Odoo (Community y Enterprise):
  l10n_py (plan de cuentas), l10n_py_base (RUC, geografía), l10n_py_account (timbrado, IVA),
  l10n_py_edi_base (factura electrónica), l10n_py_edi_sifen (envío a SIFEN).
Y renombra el prefijo técnico l10n_py -> nodica_py (objetos, campos, ids, archivos) para no chocar con
OCA ni con los módulos de la tienda que usan los mismos nombres.

Uso (desde la raíz del repo):  python3 -I tools/armar_nodica_l10n_py.py
Se corre UNA vez para crear el add-on; después el add-on se edita a mano. Volver a correrlo lo pisa.
"""
import ast
import os
import re
import shutil

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "nodica_l10n_py"
PREFIJO_VIEJO, PREFIJO_NUEVO = "l10n_py", "nodica_py"
DST = os.path.join(RAIZ, NAME)
PARTES = [("l10n_py", "chart"), ("l10n_py_base", "base"), ("l10n_py_account", "account"),
          ("l10n_py_edi_base", "edi"), ("l10n_py_edi_sifen", "sifen")]
OMITIR = {"i18n", "readme", "README.rst", "pyproject.toml", "migrations", "demo", "tests", "__pycache__"}
DEPENDS_CORE = ["account", "product", "contacts", "base_address_extended", "l10n_latam_invoice_document"]
OBJETOS_GENERICOS = [("account.move.send.edi.wizard", "nodica_py.edi.send.wizard"),
                     ("account.authorization", "nodica_py.authorization")]
CODIGO_VIEJO, CODIGO_NUEVO = "py", "py_nodica"   # código del plan: el país va adelante (Odoo lo deduce de ahí)
# Pruebas de la migración desde versiones viejas de OCA: el add-on no trae esa migración
PRUEBAS_OMITIDAS = {"test_migration_iva_affectation.py"}
MARCA = "\x00MODULO\x00"   # marcador temporal para el nombre del add-on (contiene «l10n_py»)


def reescribir(txt):
    # 1) Rutas de import de Python entre los módulos de OCA -> subpaquetes del add-on
    for mod, sub in PARTES:
        txt = txt.replace(f"odoo.addons.{mod}.", f"odoo.addons.{MARCA}.{sub}.")
    # 2) ids XML «módulo.id» de los módulos de OCA -> «nodica_l10n_py.id»
    for mod, _ in sorted(PARTES, key=lambda p: -len(p[0])):
        if mod == "l10n_py":
            # «l10n_py.» es también el prefijo de objetos (l10n_py.edi.connector) y de parámetros:
            # del módulo del plan solo se reescriben sus ids XML reales (model_*, field_*)
            txt = re.sub(r"\bl10n_py\.(?=(model_|field_))", f"{MARCA}.", txt)
        else:
            txt = re.sub(rf"\b{mod}\.(?=[a-z_])", f"{MARCA}.", txt)
    # 3) Objetos de OCA con nombre genérico (chocarían con OCA instalado): al prefijo propio
    for viejo, nuevo in OBJETOS_GENERICOS:
        txt = txt.replace(viejo, nuevo).replace(viejo.replace(".", "_"), nuevo.replace(".", "_"))
    # 4) Prefijo técnico: objetos, campos, grupos, parámetros, etiquetas de prueba
    txt = txt.replace(PREFIJO_VIEJO, PREFIJO_NUEVO)
    # 5) Código del plan de cuentas (no el país: setup_country("py") y countries quedan)
    txt = re.sub(r'(@template\(|setup_chart_template\()"py"', rf'\1"{CODIGO_NUEVO}"', txt)
    txt = re.sub(r'"py"(, company=)', rf'"{CODIGO_NUEVO}"\1', txt)
    txt = txt.replace('chart_template, "py")', f'chart_template, "{CODIGO_NUEVO}")')
    return txt.replace(MARCA, NAME)


def nombre_nuevo(n):
    n = n.replace("account_authorization", "nodica_py_authorization")
    return n.replace(PREFIJO_VIEJO, PREFIJO_NUEVO)


def renombrar_rutas(base):
    for root, dirs, files in os.walk(base, topdown=False):
        for n in files + dirs:
            if nombre_nuevo(n) != n:
                os.rename(os.path.join(root, n), os.path.join(root, nombre_nuevo(n)))


shutil.rmtree(DST, ignore_errors=True)
os.makedirs(DST)
manifest = {
    "name": "Paraguay - Contabilidad y Factura Electrónica (Nodica)",
    "version": "20.0.0.1.0",
    "category": "Accounting/Localizations/Account Charts",   # Odoo solo detecta planes de cuentas en esta categoría
    "countries": ["py"],   # Odoo carga el plan paraguayo al instalar en una empresa de Paraguay
    "summary": "Localización paraguaya completa con factura electrónica, basada en OCA l10n-paraguay",
    "author": "Nodica, basado en KMEE / Odoo Community Association (OCA)",
    "license": "LGPL-3",
    "depends": list(DEPENDS_CORE),
    "external_dependencies": {"python": []},
    "data": [],
    "installable": True,
    "application": False,
}
tests_init = []
for mod, sub in PARTES:
    m = ast.literal_eval(open(os.path.join(RAIZ, mod, "__manifest__.py")).read())
    for d in m["depends"]:
        if d not in manifest["depends"] and not d.startswith(PREFIJO_VIEJO) and d != "base":
            manifest["depends"].append(d)
    manifest["external_dependencies"]["python"] += m.get("external_dependencies", {}).get("python", [])
    manifest["data"] += [nombre_nuevo(f"{sub}/{d}") for d in m.get("data", [])]
    shutil.copytree(os.path.join(RAIZ, mod), os.path.join(DST, sub), ignore=lambda d, fs: [f for f in fs if f in OMITIR])
    os.remove(os.path.join(DST, sub, "__manifest__.py"))
    origen_tests = os.path.join(RAIZ, mod, "tests")
    if os.path.isdir(origen_tests):
        destino = os.path.join(DST, "tests", f"{sub}_t")
        shutil.copytree(origen_tests, destino, ignore=shutil.ignore_patterns("__pycache__", *PRUEBAS_OMITIDAS))
        ini = os.path.join(destino, "__init__.py")
        if os.path.exists(ini):   # el __init__ de OCA importa también las pruebas omitidas
            lineas = open(ini, encoding="utf-8").read().splitlines(keepends=True)
            open(ini, "w", encoding="utf-8").writelines(
                l for l in lineas if not any(o[:-3] in l for o in PRUEBAS_OMITIDAS))
        for f in os.listdir(destino):   # «..» ya no es el módulo: ahora las pruebas están dos niveles abajo
            if f.endswith(".py"):
                p = os.path.join(destino, f)
                s = open(p, encoding="utf-8").read()
                s = re.sub(r"from \.\.(\w)", rf"from ...{sub}.\1", s).replace("from .. import", f"from ...{sub} import")
                open(p, "w", encoding="utf-8").write(s)
        for f in sorted(os.listdir(origen_tests)):
            if f.startswith("test_") and f.endswith(".py") and f not in PRUEBAS_OMITIDAS:
                alias = nombre_nuevo(f"test_{sub}__{f[5:-3]}")
                tests_init.append(f"from .{sub}_t import {nombre_nuevo(f[:-3])} as {alias}")
manifest["external_dependencies"]["python"] = sorted(set(manifest["external_dependencies"]["python"]))

# Plan de cuentas: Odoo 20 lee los CSV desde <módulo>/data/template y detecta el plan importando <módulo>.models
# El código del plan también se renombra (py -> nodica_py): si no, Odoo puede elegir el plan «py» de OCA.
os.makedirs(os.path.join(DST, "data", "template"))
for f in os.listdir(os.path.join(RAIZ, "l10n_py", "data", "template")):
    shutil.copy(os.path.join(RAIZ, "l10n_py", "data", "template", f),
                os.path.join(DST, "data", "template", f.replace(f"-{CODIGO_VIEJO}.csv", f"-{CODIGO_NUEVO}.csv")))
os.makedirs(os.path.join(DST, "models"))
open(os.path.join(DST, "models", "__init__.py"), "w").write("from ..chart.models import template_py\n")

# El hook de l10n_py_account solo carga datos de demostración con el plan: no se usa
open(os.path.join(DST, "account", "__init__.py"), "w").write("from . import models\n")

for root, _, files in os.walk(DST):
    for f in files:
        if f.endswith((".py", ".xml", ".csv")):
            p = os.path.join(root, f)
            s = open(p, encoding="utf-8").read()
            n = reescribir(s)
            if n != s:
                open(p, "w", encoding="utf-8").write(n)
renombrar_rutas(DST)

open(os.path.join(DST, "__init__.py"), "w").write("".join(f"from . import {sub}\n" for _, sub in PARTES))
open(os.path.join(DST, "tests", "__init__.py"), "w").write("\n".join(tests_init) + "\n")
for _, sub in PARTES:
    open(os.path.join(DST, "tests", f"{sub}_t", "__init__.py"), "a").close()
with open(os.path.join(DST, "__manifest__.py"), "w") as fh:
    fh.write("# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).\n")
    fh.write("# Generado por tools/armar_nodica_l10n_py.py a partir de OCA l10n-paraguay 20.0.\n")
    fh.write("{\n" + "".join(f"    {k!r}: {v!r},\n" for k, v in manifest.items()) + "}\n")

restos = []
for root, _, files in os.walk(DST):
    for f in files:
        if f.endswith((".py", ".xml", ".csv")):
            s = open(os.path.join(root, f), encoding="utf-8").read()
            if re.search(r"\bl10n_py(?!_)|\bl10n_py_|account\.authorization|account\.move\.send\.edi\.wizard", s):
                restos.append(os.path.relpath(os.path.join(root, f), DST))
print("depends:", manifest["depends"])
print("python:", manifest["external_dependencies"]["python"])
print("data:", len(manifest["data"]), "archivos; pruebas:", len(tests_init), "módulos")
print("archivos con «l10n_py» sin renombrar:", restos or "ninguno")
