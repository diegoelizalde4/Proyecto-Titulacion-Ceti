# -*- coding: utf-8 -*-
"""Descarga el detalle de uso de Azure y lo deja en datos/azure_uso_diario.csv (sólo lectura).

Uso (con `az login` hecho):
    ai/.venv/Scripts/python.exe docs/proyecto-doc/costos/descargar.py 2026-09-01 2026-10-31

La suscripción Azure for Students está en un contrato MCA (Microsoft Customer Agreement): en el
ámbito de la suscripción la API de consumo sólo devuelve el mes en curso, así que se consulta en el
ámbito del perfil de facturación, que acepta startDate y endDate. Las cuentas se descubren con la
API de facturación; no se guardan identificadores en el repositorio. El CSV no lleva nombres ni
identificadores de la cuenta: sólo fecha, recurso, medidor, cantidad, precio y costo.
"""
import csv
import json
import os
import subprocess
import sys

AZPY = r"C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe"   # evita az.cmd, que rompe los '&'
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "azure_uso_diario.csv")


def az_get(url):
    r = subprocess.run([AZPY, "-IBm", "azure.cli", "rest", "--method", "get", "--url", url,
                        "-o", "json"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(r.stderr[:500])
    return json.loads(r.stdout)


def perfil_de_facturacion():
    cuentas = az_get("https://management.azure.com/providers/Microsoft.Billing/billingAccounts"
                     "?api-version=2024-04-01")["value"]
    cuenta = cuentas[0]["name"]
    perfiles = az_get("https://management.azure.com/providers/Microsoft.Billing/billingAccounts/%s"
                      "/billingProfiles?api-version=2024-04-01" % cuenta)["value"]
    return cuenta, perfiles[0]["name"]


def descargar(desde, hasta):
    cuenta, perfil = perfil_de_facturacion()
    url = ("https://management.azure.com/providers/Microsoft.Billing/billingAccounts/%s/"
           "billingProfiles/%s/providers/Microsoft.Consumption/usageDetails?api-version=2023-05-01"
           "&metric=actualcost&startDate=%s&endDate=%s" % (cuenta, perfil, desde, hasta))
    filas = []
    while url:
        d = az_get(url)
        filas += [x["properties"] for x in d.get("value", [])]
        url = d.get("nextLink")
    filas.sort(key=lambda r: (r["date"], r["instanceName"].split("/")[-1], r["meterName"]))
    with open(SALIDA, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fecha", "recurso", "servicio", "medidor", "cantidad", "unidad",
                    "precio_unitario_usd", "costo_usd", "costo_lista_usd"])
        for r in filas:
            w.writerow([r["date"][:10], r["instanceName"].split("/")[-1].lower(),
                        r["meterCategory"], r["meterName"], round(r["quantity"], 6),
                        r["unitOfMeasure"], r["unitPrice"], round(r["costInUSD"], 6),
                        round(r.get("paygCostInUSD") or 0, 6)])
    print(len(filas), "filas ->", SALIDA)


if __name__ == "__main__":
    descargar(sys.argv[1], sys.argv[2])
