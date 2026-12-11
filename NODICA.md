# nodica_l10n_py: localización paraguaya + factura electrónica para Odoo 20 (rama `nodica-l10n-py`)

Add-on único que junta los módulos de OCA l10n-paraguay y se instala **sin tener OCA**, en Community o Enterprise.
Objetivo (Nodica): publicarlo en la tienda de Odoo y que el envío de documentos electrónicos pase por la API de Demit.

## Origen

| | |
|---|---|
| Base | OCA/l10n-paraguay, rama `20.0`, commit `825cec2` (12/10/2026) |
| Módulos juntados | `l10n_py` (plan de cuentas), `l10n_py_base` (RUC, geografía), `l10n_py_account` (timbrado, IVA), `l10n_py_edi_base` (factura electrónica), `l10n_py_edi_sifen` (envío a SIFEN) |
| Generado con | `tools/armar_nodica_l10n_py.py` (se corrió una vez; desde ahora el add-on se edita a mano) |
| Licencia | LGPL-3, igual que el original |

## Qué se renombró (para no chocar con OCA ni con módulos de la tienda)

- Prefijo técnico `l10n_py` -> `nodica_py` en objetos, campos, ids XML, grupos, parámetros y archivos.
  Ejemplo: `l10n_py.edi.connector` -> `nodica_py.edi.connector`, campo `l10n_py_ruc` -> `nodica_py_ruc`.
- Objetos de OCA con nombre genérico: `account.authorization` (timbrado) -> `nodica_py.authorization`;
  `account.move.send.edi.wizard` -> `nodica_py.edi.send.wizard`.
- Código del plan de cuentas `py` -> `py_nodica`.

## Estado verificado (11/12/2026, Odoo 20 Community 20.0-20261203)

- Instala en una base **sin OCA** (sin el código de OCA en el addons-path): plan `py_nodica`, guaraníes,
  país fiscal Paraguay, 300 cuentas, IVA 10 / 5 / exento / exonerado.
- Pruebas de OCA incluidas: todas en verde (se quitaron las 3 que prueban la migración desde versiones viejas de OCA).
- Factura 001-001-0000001 emitida y XML de SIFEN generado.
- **Falta**: probar en Enterprise; revisar el total general del XML (`dTotGralOpe` sale 0, igual que en OCA original);
  reemplazar el envío directo a SIFEN por la API de Demit.

## Tropiezos de Odoo 20 (no repetir)

1. Un plan de cuentas solo se detecta si el módulo está en la categoría `Accounting/Localizations/Account Charts`,
   declara `countries: ["py"]` y tiene `<módulo>/models/template_*.py`. Los CSV van en `<módulo>/data/template/`.
   Si falta algo, Odoo carga el plan genérico (EE.UU., dólares) sin avisar.
2. El país del plan se deduce del código, de lo que está antes del primer `_`: por eso `py_nodica` y no `nodica_py`.
3. Con dos planes del mismo país en el addons-path, Odoo los ordena por nombre de módulo: `l10n_py` (OCA) gana a
   `nodica_l10n_py` aunque no esté instalado, y Odoo lo instala solo al crear una empresa paraguaya. Por eso
   `_select_chart_template` pone primero `py_nodica`, y el repo que va a odoo.sh lleva **solo** `nodica_l10n_py`.
6. Un add-on de país sin `auto_install` no se instala junto con Facturación: si el cliente instala Facturación primero,
   la empresa queda con el plan genérico en dólares. Por eso `'auto_install': ['account']` (con `countries: ['py']`
   solo se dispara si hay una empresa paraguaya).
7. `ir.attachment.raw` no acepta `bytes`/`bytearray` sueltos en Odoo 20: envolver en `BinaryBytes(bytes(...))`.
4. `--test-tags=/nodica_l10n_py` no corre nada: Odoo 20 toma «/…py» como ruta de archivo. Usar `--test-tags=nodica_l10n_py`.
5. `l10n_py.` es a la vez nombre de módulo y prefijo de objetos: al reescribir ids XML hay que distinguirlos.

## Correr las pruebas

```
odoo -d <base> -i nodica_l10n_py --test-tags=nodica_l10n_py --stop-after-init
```
Librerías de Python: las fija `requirements.txt` (odoo.sh lo instala solo). `sifen` importa `pysifen`: NO instalar
el paquete `pysifen`. `signxml` va en 3.2.2 porque la 4.x pide una `cryptography` más nueva que la de Odoo 20.

## Correcciones posteriores a OCA (review adversarial del 11/12/2026)

- Preferencia del plan `py_nodica` cuando hay otro plan paraguayo disponible (tropiezo 3).
- `auto_install` con Facturación (tropiezo 6).
- Vista previa del KuDE: daba error al guardar el PDF (tropiezo 7; venía así de OCA).
- `xsdata` declarado como dependencia (se importaba directo y llegaba de rebote por `sifen`).
- Pruebas nuevas para la vista previa del KuDE y para la elección del plan.
