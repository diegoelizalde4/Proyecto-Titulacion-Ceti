# -*- coding: utf-8 -*-
"""Imprime en JSON las cifras de modelo.py que usa el tríptico de costos (docs/triptico/costos.mjs).

Así el tríptico, que se genera con Node, no escribe ninguna cifra a mano. El cobro de referencia de un
electrocardiograma (300 pesos, Doctoralia) vive en la sección 24 del Charter y se lee de ahí.
Uso: ai/.venv/Scripts/python.exe docs/proyecto-doc/costos/exportar.py
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import modelo as M  # noqa: E402


def _constante(archivo, nombre):
    with open(os.path.join(AQUI, "..", "charter", archivo), encoding="utf-8") as f:
        return int(re.search(r"^%s = ([\d_]+)" % nombre, f.read(), re.M).group(1).replace("_", ""))


def _ahorro_cardiologo():
    """Tiempo que el cardiólogo tendría que ahorrar por estudio para cubrir el costo, como en las
    secciones 24.4 y 24.5 del Charter: minutos con el volumen de un médico, segundos con 1 000 al mes."""
    with open(os.path.join(AQUI, "..", "charter", "seccion24.py"), encoding="utf-8") as f:
        lo, hi, h = (int(x.replace("_", "")) for x in
                     re.search(r"^CARDIOLOGO = \(([\d_]+), ([\d_]+), (\d+)\)", f.read(), re.M).groups())
    mlo, mhi = lo / (h * M.SEMANAS_MES * 60), hi / (h * M.SEMANAS_MES * 60)
    e1 = (M.costo_por_estudio(130)[0], M.costo_por_estudio(108)[1])
    e2 = M.costo_por_estudio(1000)
    return {"minutos_un_medico": [e1[0] / mhi, e1[1] / mlo], "segundos_1000": [60 * e2[0] / mhi, 60 * e2[1] / mlo],
            "sueldo_mes": [lo, hi], "horas_semana": h}


def datos():
    pc = M.proyeccion_credito()
    t_lo, t_hi = M.costo_total()
    cl, el, it, des = M.desembolso()
    hp, per = M.personal_total()
    lo, hi = M.lista_total()
    media, dmin, dmax = M.diario_estable()
    return {
        "corte": M.CORTE.isoformat(), "despliegue": M.DESPLIEGUE.isoformat(),
        "presentacion": M.PRESENTACION.isoformat(),
        "tipo_cambio": M.TIPO_CAMBIO, "iva": M.IVA, "credito_usd": M.CREDITO_USD,
        "gasto_total_usd": M.gasto_total(),
        "por_servicio_usd": M.gasto_por_servicio(),
        "filas_uso": len(M.USO),
        "diario": {"media": media, "min": dmin, "max": dmax},
        "mensual_real_usd": M.mensual_real(),
        "credito": {k: {"agotado": v["agotado"].isoformat(), "gastado": v["gastado_presentacion"],
                        "saldo": v["saldo_presentacion"], "diario": v["diario"]} for k, v in pc.items()},
        "lista": [{"componente": f[0], "min": f[3], "max": f[4]} for f in M.lista_mensual()],
        "lista_total_usd": [lo, hi],
        "por_estudio_mxn": {str(n): M.costo_por_estudio(n) for n in (108, 130, 500, 1000, 2000)},
        "semanal_mxn": M.costo_semanal_mxn(),
        "semanas": [{"de": a.isoformat(), "a": b.isoformat(), "dias": d, "usd": u} for a, b, d, u in M.gasto_semanal()],
        "claude": {"usd_mes": M.CLAUDE_USD_MES, "meses": len(M.CLAUDE_MESES), "total_mxn": cl,
                   "total_usd": M.claude_total()[0]},
        "equipo_mxn": sum(f[5] for f in M.equipo()), "laptop_ref_mxn": M.LAPTOP_REF_MXN,
        "tasa_computo": M.TASA_COMPUTO,
        "luz_mxn": el, "kwh_mxn": M.KWH_MXN, "internet_mxn": it, "internet_mes_mxn": M.INTERNET_MXN_MES,
        "horas_semana": M.HORAS_SEMANA, "horas_integrante": M.horas_por_integrante(),
        "horas_persona": hp, "tarifa_hora": M.TARIFA_MXN_HORA, "sueldo_ref": M.SUELDO_REF,
        "periodos": [{"fechas": p[0], "que": p[1], "semanas": p[2]} for p in M.PERIODOS],
        "personal_mxn": per,
        "resumen": [{"rubro": r[0], "quien": r[1], "min": r[2], "max": r[3]} for r in M.resumen()],
        "costo_total_mxn": [t_lo, t_hi], "reserva_mxn": M.reserva_mxn(), "desembolso_mxn": des,
        "nube_presentacion_mxn": [x * M.TIPO_CAMBIO for x in M.nube_hasta_presentacion()],
        "calendario": [{"mes": f[0], "claude": f[1], "nube": f[2], "luz": f[3], "internet": f[4],
                        "desembolso": f[5], "personal": f[6]} for f in M.calendario()],
        "no_ejercidos": [{"que": x[0], "costo": x[1], "por_que": x[3]} for x in M.NO_EJERCIDOS],
        "actions_min": M.ACTIONS_MIN_SEP, "actions_gratis": M.ACTIONS_MIN_GRATIS,
        "cobro_ecg_mxn": _constante("seccion24.py", "COBRO_ECG"),
        "ahorro_cardiologo": _ahorro_cardiologo(),
        "vcpu_activo_usd_s": M.P["vcpu_activo"],
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(datos(), ensure_ascii=False, indent=1))
