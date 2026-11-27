#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lector y evaluador determinista de sesiones de neurografía.

Lee un JSON de sesión, calcula los bloques T/L/P/I, la banda y la confianza,
y produce una devolución con lectura del dibujo y cuidado y acompañamiento.

Uso:
    python evaluar_sesion.py --plantilla
    python evaluar_sesion.py --entrada sesion.json --salida devolucion.md --json resultados.json
    python evaluar_sesion.py --self-test

Sin dependencias externas (Python 3.8+).
"""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import sys
import tempfile
from pathlib import Path

RUBRICA_DEFECTO = Path(__file__).resolve().parent.parent / "assets" / "rubrica.json"
BLOQUES = ("T", "L", "P", "I")
SECCION = {"T": "tecnica", "L": "lectura", "P": "proceso", "I": "integracion"}
CLAVES_TECNICA_EXTRA = {"fuente"}
NIVELES = ("usuario_basico", "especialista", "instructor", "desconocido")
MODALIDADES = ("remoto", "presencial", "mixto")
CALIDADES = ("buena", "aceptable", "insuficiente")
ESCALAS = ("suds", "tension", "claridad")


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #
def cargar_rubrica(ruta: Path) -> dict:
    with open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


def plantilla() -> dict:
    """JSON de sesión vacío, listo para rellenar."""
    return {
        "meta": {
            "alias": "C-01",
            "fecha": "AAAA-MM-DD",
            "algoritmo": "ARL",
            "duracion_min": 75,
            "nivel": "usuario_basico",
            "modalidad": "remoto",
        },
        "modo": "imagen",
        "observaciones": [],
        "supuesto": "",
        "pre": {"suds": None, "tension": None, "claridad": None, "tema_1_0": ""},
        "post": {"suds": None, "tension": None, "claridad": None, "tema_2_0": ""},
        "tecnica": {"fuente": "imagen", "T1": None, "T2": None, "T3": None, "T4": None, "T5": None},
        "lectura": {"L1": None, "L2": None, "L3": None, "L4": None},
        "proceso": {"P1": None, "P2": None, "P3": None},
        "integracion": {"I1": None, "I2": None, "I3": None},
        "evidencias": {},
        "imagen": {"calidad": "buena", "consentimiento": True},
        "cuidado": {"nota": "", "segunda_opinion": False},
        "reflexion": {"insight": "", "micro_accion": "", "fecha_revision": ""},
        "lectura_texto": "",
        "notas": "",
    }


def _es_numero(valor) -> bool:
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _validar_nota(valor, nombre: str, errores: list) -> None:
    if valor is None:
        return
    if not isinstance(valor, int) or isinstance(valor, bool):
        errores.append(f"'{nombre}' debe ser entero 0–4 o null (recibido: {valor!r}).")
    elif not 0 <= valor <= 4:
        errores.append(f"'{nombre}' fuera de rango 0–4: {valor}.")


def _validar_escala(valor, nombre: str, errores: list) -> None:
    if valor is None:
        return
    if not _es_numero(valor) or not 0 <= valor <= 10:
        errores.append(f"'{nombre}' debe ser un número 0–10 o null (recibido: {valor!r}).")


def validar(sesion: dict, rubrica: dict) -> list:
    """Devuelve una lista de errores. Vacía si la sesión es válida."""
    errores = []
    if not isinstance(sesion, dict):
        return ["La sesión debe ser un objeto JSON."]

    meta = sesion.get("meta")
    if not isinstance(meta, dict):
        errores.append("'meta' debe ser un objeto.")
    else:
        for clave in ("alias", "fecha", "algoritmo", "duracion_min", "nivel"):
            if clave not in meta:
                errores.append(f"Falta 'meta.{clave}'.")
        if "alias" in meta and (not isinstance(meta["alias"], str) or not meta["alias"].strip()):
            errores.append("'meta.alias' debe ser texto no vacío.")
        if "fecha" in meta and not isinstance(meta["fecha"], str):
            errores.append("'meta.fecha' debe ser texto (AAAA-MM-DD).")
        if "algoritmo" in meta:
            if not isinstance(meta["algoritmo"], str):
                errores.append("'meta.algoritmo' debe ser texto.")
            else:
                permitidos = set(rubrica.get("t3_por_algoritmo", {}).keys())
                if meta["algoritmo"] not in permitidos:
                    errores.append(f"'meta.algoritmo' desconocido: {meta['algoritmo']!r}.")
        if "duracion_min" in meta and (not _es_numero(meta["duracion_min"]) or not 0 <= meta["duracion_min"] <= 600):
            errores.append("'meta.duracion_min' debe ser un número entre 0 y 600.")
        if "nivel" in meta and meta["nivel"] not in NIVELES:
            errores.append(f"'meta.nivel' debe ser uno de {NIVELES}.")
        if "modalidad" in meta and meta["modalidad"] not in MODALIDADES:
            errores.append(f"'meta.modalidad' debe ser uno de {MODALIDADES}.")

    modo = sesion.get("modo")
    if modo not in ("imagen", "autoinforme"):
        errores.append("'modo' debe ser 'imagen' o 'autoinforme'.")

    tecnica = sesion.get("tecnica")
    if not isinstance(tecnica, dict):
        errores.append("'tecnica' debe ser un objeto.")
        tecnica = {}
    if "fuente" in tecnica:
        fuente = tecnica["fuente"]
        if not isinstance(fuente, str) or fuente not in ("imagen", "autoinforme"):
            errores.append("'tecnica.fuente' debe ser 'imagen' o 'autoinforme'.")
            fuente = None
    else:
        fuente = modo
    if fuente and modo in ("imagen", "autoinforme") and fuente != modo:
        errores.append("'tecnica.fuente' debe coincidir con 'modo'.")
    es_imagen = modo == "imagen" or fuente == "imagen"

    for bloque in BLOQUES:
        seccion = sesion.get(SECCION[bloque], {})
        if seccion is None:
            seccion = {}
        if not isinstance(seccion, dict):
            errores.append(f"'{SECCION[bloque]}' debe ser un objeto.")
            continue
        esperadas = set(rubrica["bloques"][bloque]["criterios"])
        for clave, valor in seccion.items():
            if bloque == "T" and clave in CLAVES_TECNICA_EXTRA:
                continue
            if clave not in esperadas:
                errores.append(f"Criterio desconocido '{clave}' en '{SECCION[bloque]}'.")
                continue
            _validar_nota(valor, f"{SECCION[bloque]}.{clave}", errores)

    for momento in ("pre", "post"):
        bloque = sesion.get(momento, {})
        if bloque is None:
            bloque = {}
        if not isinstance(bloque, dict):
            errores.append(f"'{momento}' debe ser un objeto.")
            continue
        for escala in ESCALAS:
            _validar_escala(bloque.get(escala), f"{momento}.{escala}", errores)
        for clave in ("tema_1_0", "tema_2_0"):
            if clave in bloque and not isinstance(bloque[clave], str):
                errores.append(f"'{momento}.{clave}' debe ser texto.")

    evidencias = sesion.get("evidencias", {})
    if evidencias is None:
        evidencias = {}
    if not isinstance(evidencias, dict):
        errores.append("'evidencias' debe ser un objeto.")
        evidencias = {}
    else:
        permitidas = set(rubrica["criterios"].keys())
        for clave, valor in evidencias.items():
            if clave not in permitidas:
                errores.append(f"Evidencia de criterio desconocido: '{clave}'.")
            elif not isinstance(valor, str):
                errores.append(f"La evidencia de '{clave}' debe ser texto.")

    if es_imagen:
        for bloque in ("T", "L"):
            for cid in rubrica["bloques"][bloque]["criterios"]:
                valor = sesion.get(SECCION[bloque], {}).get(cid) if isinstance(sesion.get(SECCION[bloque]), dict) else None
                if valor is not None and not str(evidencias.get(cid, "")).strip():
                    errores.append(f"Falta evidencia observable para '{cid}' en modo imagen.")

    imagen = sesion.get("imagen")
    if imagen is not None:
        if not isinstance(imagen, dict):
            errores.append("'imagen' debe ser un objeto.")
        else:
            if imagen.get("calidad") not in CALIDADES:
                errores.append(f"'imagen.calidad' debe ser uno de {CALIDADES}.")
            if es_imagen and imagen.get("calidad") == "insuficiente":
                errores.append("La imagen es insuficiente; pide otra foto o usa la vía autoinforme.")
            if not isinstance(imagen.get("consentimiento"), bool):
                errores.append("'imagen.consentimiento' debe ser true/false.")
            elif es_imagen and imagen.get("consentimiento") is not True:
                errores.append("Sin consentimiento de análisis no se lee la imagen; usa la vía autoinforme.")
    elif modo == "imagen":
        errores.append("En modo imagen falta el objeto 'imagen' con calidad y consentimiento.")

    cuidado = sesion.get("cuidado", {})
    if cuidado is None:
        cuidado = {}
    if not isinstance(cuidado, dict):
        errores.append("'cuidado' debe ser un objeto con 'nota' y 'segunda_opinion'.")
    else:
        for clave, valor in cuidado.items():
            if clave not in ("nota", "segunda_opinion"):
                errores.append(f"Clave de cuidado desconocida: '{clave}'.")
            elif clave == "nota" and not isinstance(valor, str):
                errores.append("'cuidado.nota' debe ser texto.")
            elif clave == "segunda_opinion" and not isinstance(valor, bool):
                errores.append("'cuidado.segunda_opinion' debe ser true/false.")

    reflexion = sesion.get("reflexion", {})
    if reflexion is None:
        reflexion = {}
    if not isinstance(reflexion, dict):
        errores.append("'reflexion' debe ser un objeto.")
    else:
        for clave in ("insight", "micro_accion", "fecha_revision"):
            if clave in reflexion and not isinstance(reflexion[clave], str):
                errores.append(f"'reflexion.{clave}' debe ser texto.")

    if "notas" in sesion and not isinstance(sesion["notas"], str):
        errores.append("'notas' debe ser texto.")
    if "supuesto" in sesion and not isinstance(sesion["supuesto"], str):
        errores.append("'supuesto' debe ser texto.")
    if "lectura_texto" in sesion and not isinstance(sesion["lectura_texto"], str):
        errores.append("'lectura_texto' debe ser texto.")
    if "observaciones" in sesion:
        obs = sesion["observaciones"]
        if not isinstance(obs, list):
            errores.append("'observaciones' debe ser una lista de textos.")
        else:
            if len(obs) > 7:
                errores.append("'observaciones' admite como máximo 7 elementos.")
            for i, o in enumerate(obs):
                if not isinstance(o, str) or not o.strip():
                    errores.append(f"'observaciones[{i}]' debe ser texto no vacío.")

    return errores


# --------------------------------------------------------------------------- #
# Evaluación
# --------------------------------------------------------------------------- #
def _media(valores: list) -> float:
    return round(sum(valores) / len(valores), 2)


def evaluar(sesion: dict, rubrica: dict) -> dict:
    meta = sesion.get("meta", {}) or {}
    tecnica = sesion.get("tecnica", {}) or {}
    fuente = tecnica.get("fuente") or sesion.get("modo") or "autoinforme"
    evidencias = sesion.get("evidencias", {}) or {}
    pre = sesion.get("pre", {}) or {}
    post = sesion.get("post", {}) or {}
    tope = 3

    criterios = {}
    ajustes = []
    for bloque in BLOQUES:
        seccion = sesion.get(SECCION[bloque], {}) or {}
        for cid in rubrica["bloques"][bloque]["criterios"]:
            original = seccion.get(cid)
            final = original
            ajustado = False
            if bloque == "T" and original is not None and fuente == "autoinforme" and original > tope:
                final = tope
                ajustado = True
                ajustes.append(f"{cid}: {original} → {tope} (sin verificación visual)")
            criterios[cid] = {
                "bloque": bloque,
                "nombre": rubrica["criterios"][cid]["nombre"],
                "valor": final,
                "valor_declarado": original,
                "ajustado": ajustado,
                "fuente": fuente if bloque == "T" else "dialogo/lectura",
                "evidencia": evidencias.get(cid, ""),
            }

    bloques = {}
    for bloque in BLOQUES:
        ids = rubrica["bloques"][bloque]["criterios"]
        disponibles = [criterios[c]["valor"] for c in ids if criterios[c]["valor"] is not None]
        cobertura = round(len(disponibles) / len(ids), 2)
        bloques[bloque] = {
            "nombre": rubrica["bloques"][bloque]["nombre"],
            "peso": rubrica["bloques"][bloque]["peso"],
            "puntuacion": _media(disponibles) if disponibles else None,
            "cobertura": cobertura,
            "evaluables": len(disponibles),
            "total": len(ids),
            "incompleto": cobertura < 0.7,
        }

    con_puntuacion = [b for b in BLOQUES if bloques[b]["puntuacion"] is not None]
    if con_puntuacion:
        peso_total = sum(bloques[b]["peso"] for b in con_puntuacion)
        total = round(sum(bloques[b]["puntuacion"] * bloques[b]["peso"] for b in con_puntuacion) / peso_total, 2)
    else:
        total = None
    parcial = (
        len(con_puntuacion) < 4
        or any(bloques[b]["incompleto"] for b in BLOQUES)
        or criterios["T2"]["valor"] is None
    )

    banda = None
    if total is not None and not parcial:
        for candidata in rubrica["bandas"]:
            if total <= candidata["hasta"]:
                banda = candidata
                break
        banda = banda or rubrica["bandas"][-1]

    deltas = {}
    for escala in ESCALAS:
        a, b = pre.get(escala), post.get(escala)
        deltas[escala] = round(b - a, 2) if _es_numero(a) and _es_numero(b) else None
    d_suds = deltas["suds"]
    if d_suds is None:
        lectura_suds = "sin datos"
    elif d_suds <= -3:
        lectura_suds = "descenso claro del malestar"
    elif d_suds < 0:
        lectura_suds = "descenso leve del malestar"
    elif d_suds == 0:
        lectura_suds = "sin cambio en el malestar"
    else:
        lectura_suds = "aumento del malestar: revisar encuadre"

    cuidado = sesion.get("cuidado", {}) or {}
    cuidado_nota = str(cuidado.get("nota", "") or "").strip()
    segunda_opinion = bool(cuidado.get("segunda_opinion", False))

    if any(bloques[b]["incompleto"] for b in BLOQUES):
        confianza = "insuficiente"
    elif fuente == "imagen":
        ids_tl = rubrica["bloques"]["T"]["criterios"] + rubrica["bloques"]["L"]["criterios"]
        con_evidencia = sum(
            1 for c in ids_tl
            if criterios[c]["valor"] is not None and str(evidencias.get(c, "")).strip()
        )
        nulos = sum(1 for c in ids_tl if criterios[c]["valor"] is None)
        calidad = (sesion.get("imagen", {}) or {}).get("calidad", "aceptable")
        if calidad == "insuficiente":
            confianza = "insuficiente"
        else:
            confianza = "media-alta" if (calidad == "buena" and con_evidencia >= 7 and nulos <= 1) else "media"
    else:
        confianza = "limitada"

    observaciones = [
        str(o).strip() for o in (sesion.get("observaciones") or []) if str(o).strip()
    ]
    if fuente == "imagen" and len(observaciones) < 3:
        confianza = "insuficiente"

    reflexion = sesion.get("reflexion", {}) or {}
    cierre_incompleto = not reflexion.get("micro_accion") or not reflexion.get("fecha_revision")
    t2 = criterios["T2"]["valor"]
    l_block = bloques["L"]["puntuacion"]
    if t2 is None or confianza == "insuficiente":
        recomendacion = "completar_datos"
    elif t2 < 3:
        recomendacion = "redondeo"
    elif total is not None and total < 1.5:
        recomendacion = "reiniciar"
    elif total is not None and total >= 2.5 and d_suds is not None and d_suds <= -2:
        if l_block is not None and l_block < 2.5:
            recomendacion = "profundizar_lectura"
        else:
            recomendacion = "avanzar"
    else:
        recomendacion = "consolidar"
    if recomendacion == "avanzar" and cierre_incompleto:
        recomendacion = "completar_datos"

    puntuables = [(cid, c) for cid, c in criterios.items() if c["valor"] is not None]
    fortalezas_ids = []
    for bloque in BLOQUES:
        candidatos = [(cid, c) for cid, c in puntuables if c["bloque"] == bloque and c["valor"] >= 3]
        if candidatos:
            candidatos.sort(key=lambda kv: (-kv[1]["valor"], kv[0]))
            fortalezas_ids.append(candidatos[0][0])
    for cid, c in sorted(puntuables, key=lambda kv: (-kv[1]["valor"], kv[0])):
        if c["valor"] >= 3 and cid not in fortalezas_ids:
            fortalezas_ids.append(cid)
        if len(fortalezas_ids) >= 3:
            break
    fortalezas_ids = fortalezas_ids[:3]

    candidatos_mejora = sorted(
        [(cid, c) for cid, c in puntuables if c["valor"] <= 2],
        key=lambda kv: (0 if kv[0] in ("T2", "L1", "L2", "L3", "L4") else 1, kv[1]["valor"], kv[0]),
    )
    mejoras_ids = [cid for cid, _ in candidatos_mejora[:2]]

    def _feedback(cid, tipo):
        return rubrica["criterios"][cid]["feedback"][tipo]

    fortalezas = [
        {
            "criterio": cid,
            "nombre": criterios[cid]["nombre"],
            "texto": _feedback(cid, "fortaleza"),
            "evidencia": criterios[cid]["evidencia"],
        }
        for cid in fortalezas_ids
    ]
    mejoras = [
        {
            "criterio": cid,
            "nombre": criterios[cid]["nombre"],
            "texto": _feedback(cid, "mejora"),
            "ejercicio": _feedback(cid, "ejercicio"),
        }
        for cid in mejoras_ids
    ]

    lectura_detalle = []
    for cid in rubrica["bloques"]["L"]["criterios"]:
        valor = criterios[cid]["valor"]
        if valor is None:
            continue
        lectura_detalle.append(
            {
                "criterio": cid,
                "nombre": criterios[cid]["nombre"],
                "valor": valor,
                "evidencia": criterios[cid]["evidencia"],
                "texto": _feedback(cid, "fortaleza" if valor >= 3 else "mejora"),
            }
        )
    lectura_sintetica = " ".join(f"{x['nombre'].lower()}: {x['texto']}" for x in lectura_detalle)
    lectura_texto = str(sesion.get("lectura_texto", "") or "").strip()
    if lectura_texto:
        lectura_sintetica = lectura_texto
    elif not lectura_sintetica:
        lectura_sintetica = "No hay datos suficientes para una lectura del dibujo; pide una descripción o una foto."
    else:
        lectura_sintetica = "Lectura pendiente de redactar. El agente debe sintetizar L1–L4 y confirmarla con el cliente."

    avisos = []
    if fuente == "imagen" and not evidencias:
        avisos.append("La puntuación técnica y de lectura no tiene evidencias citadas.")
    if fuente == "imagen" and len(observaciones) < 3:
        avisos.append(
            "Falta la prueba de visión: la lectura no cita nada que solo se vea en la hoja."
        )
    if fuente == "autoinforme":
        avisos.append("Lectura a partir de la descripción: sin verificación visual, la técnica se estima con tope 3.")
    if parcial:
        avisos.append("Faltan criterios por evaluar: la lectura es parcial.")
    if pre.get("suds") is None or post.get("suds") is None:
        avisos.append("Faltan escalas pre/post de malestar: pedir 0–10 antes y después.")
    if cierre_incompleto:
        avisos.append("Falta micro-acción o fecha de revisión: completar antes de cerrar.")

    confirmaciones = []
    if fuente == "autoinforme":
        confirmaciones.append(
            "Si puedes, envíame una foto de la hoja completa: con ella verifico trazos, cruces y zonas que el relato no muestra."
        )
    if (sesion.get("imagen", {}) or {}).get("calidad") == "insuficiente":
        confirmaciones.append(
            "Si puedes, envíame un primer plano de la zona que queda borrosa; con eso completo la lectura."
        )
    if confianza in ("limitada", "insuficiente") and fuente != "autoinforme":
        confirmaciones.append(
            "Dime qué parte de esta lectura te resuena y qué parte no; con eso ajusto la hipótesis."
        )
    if segunda_opinion:
        confirmaciones.append("Si quieres, te ayudo a preparar qué contarle a la segunda opinión.")

    return {
        "meta": meta,
        "modo": fuente,
        "observaciones": observaciones,
        "supuesto": str(sesion.get("supuesto", "") or "").strip(),
        "criterios": criterios,
        "bloques": bloques,
        "total": total,
        "total_calculado": total,
        "parcial": parcial,
        "banda": None if parcial else banda,
        "deltas": deltas,
        "lectura_suds": lectura_suds,
        "cuidado": {
            "nota": cuidado_nota,
            "segunda_opinion": segunda_opinion,
            "texto": rubrica["recomendaciones"]["segunda_opinion"],
        },
        "confianza": confianza,
        "ajustes_sin_imagen": ajustes,
        "recomendacion": {"clave": recomendacion, "texto": rubrica["recomendaciones"][recomendacion]},
        "lectura_detalle": lectura_detalle,
        "lectura_sintetica": lectura_sintetica,
        "fortalezas": fortalezas,
        "mejoras": mejoras,
        "avisos": avisos,
        "confirmaciones": confirmaciones,
        "nota_alcance": rubrica["nota_alcance"],
    }


# --------------------------------------------------------------------------- #
# Informe Markdown
# --------------------------------------------------------------------------- #
def _fmt(valor, guion="—"):
    return guion if valor is None else str(valor)


def informe_markdown(sesion: dict, r: dict, rubrica: dict, con_evidencias: bool = True) -> str:
    meta = sesion.get("meta", {}) or {}
    pre, post = sesion.get("pre", {}) or {}, sesion.get("post", {}) or {}
    reflexion = sesion.get("reflexion", {}) or {}
    L = []
    a = L.append

    a("# Lectura de tu dibujo de neurografía")
    a("")
    a("> Lectura formativa basada en el método de Pavel Piskarev (NeuroGraphica®). Es una interpretación que se confirma contigo, no una medida psicométrica.")
    a("")
    a(
        f"**Alias:** {meta.get('alias', '—')} · **Fecha:** {meta.get('fecha', '—')} · "
        f"**Algoritmo:** {meta.get('algoritmo', '—')} · **Duración:** {_fmt(meta.get('duracion_min'))} min"
    )
    a(f"**Vía:** {'imagen del dibujo' if r['modo'] == 'imagen' else 'descripción del cliente (sin imagen)'}")
    a("")

    n = 1
    a(f"## {n}. Lectura del dibujo")
    a("")
    if r["observaciones"]:
        a("**Lo que veo:**" if r["modo"] == "imagen" else "**Lo que describes:**")
        a("")
        for obs in r["observaciones"]:
            a(f"- {obs}")
        a("")
    elif r["modo"] == "imagen":
        a("**Falta la prueba de visión:** no hay observaciones concretas de la hoja. La lectura que sigue es tentativa y la confianza queda en insuficiente.")
        a("")
    if r["modo"] == "imagen":
        a("Lo que el método permite leer:")
    else:
        a("Lectura a partir de tu descripción (sin verificación visual):")
    a("")
    if r["lectura_detalle"]:
        for x in r["lectura_detalle"]:
            linea = f"- **{x['criterio']} · {x['nombre']} ({x['valor']}/4):** {x['texto']}"
            if con_evidencias and x["evidencia"]:
                linea += f" _Evidencia: {x['evidencia'].rstrip('. ')}._"
            a(linea)
        a("")
        a(f"**Síntesis:** {r['lectura_sintetica']}")
    else:
        a("No hay datos suficientes para una lectura. Pide una descripción de las formas, los colores y las zonas, o una foto de la hoja completa.")
    a("")

    n += 1
    a(f"## {n}. Cuidado y acompañamiento")
    a("")
    if r["cuidado"]["nota"]:
        a(f"- **Nota:** {r['cuidado']['nota']}")
    a(f"- **Segunda opinión:** {r['cuidado']['texto']}")
    if r["cuidado"]["segunda_opinion"]:
        a("- **Has pedido una segunda opinión:** puedo ayudarte a preparar qué contarle.")
    a("")

    n += 1
    a(f"## {n}. Cómo entraste y cómo saliste")
    a("")
    a("| Medida (0–10) | Antes | Después | Cambio |")
    a("|---|---|---|---|")
    etiquetas = {"suds": "Malestar con el tema", "tension": "Tensión corporal", "claridad": "Claridad sobre qué hacer"}
    for clave in ESCALAS:
        d = r["deltas"][clave]
        signo = "" if d is None else ("+" if d > 0 else "")
        a(f"| {etiquetas[clave]} | {_fmt(pre.get(clave))} | {_fmt(post.get(clave))} | {signo}{_fmt(d)} |")
    a("")
    a(f"Lectura: **{r['lectura_suds']}**.")
    a("")

    if pre.get("tema_1_0") or post.get("tema_2_0") or r.get("supuesto"):
        n += 1
        a(f"## {n}. Tu tema, antes y después")
        a("")
        if pre.get("tema_1_0"):
            a(f"- **Antes:** «{pre['tema_1_0']}»")
        if r.get("supuesto"):
            a(f"- **Supuesto:** «{r['supuesto']}»")
        if post.get("tema_2_0"):
            a(f"- **Ahora:** «{post['tema_2_0']}»")
        a("")

    n += 1
    a(f"## {n}. Lo que está bien")
    a("")
    if r["fortalezas"]:
        for f in r["fortalezas"]:
            linea = f"- **{f['nombre']}.** {f['texto']}"
            if con_evidencias and f["evidencia"]:
                linea += f" _Evidencia: {f['evidencia'].rstrip('. ')}._"
            a(linea)
    else:
        a("- No hay criterios consolidados; el foco ahora es el cierre seguro y el apoyo.")
    a("")

    n += 1
    a(f"## {n}. Lo que puedes trabajar")
    a("")
    if r["mejoras"]:
        for m in r["mejoras"]:
            a(f"- **{m['nombre']}.** {m['texto']}")
            a(f"  - *Ejercicio:* {m['ejercicio']}")
    else:
        a("- No hay puntos débiles claros. Mantén el mismo cuidado y profundiza en la lectura.")
    a("")

    n += 1
    a(f"## {n}. Recomendación")
    a("")
    a(f"**{r['recomendacion']['texto']}**")
    a("")

    n += 1
    a(f"## {n}. Valoración por bloques")
    a("")
    a("| Bloque | Puntuación (0–4) | Criterios evaluados | Peso |")
    a("|---|---|---|---|")
    for b in BLOQUES:
        info = r["bloques"][b]
        marca = " (estimado)" if b == "T" and r["modo"] == "autoinforme" else ""
        a(f"| {info['nombre']}{marca} | {_fmt(info['puntuacion'])} | {info['evaluables']}/{info['total']} | {int(info['peso']*100)}% |")
    a("")
    if r["total"] is not None and r["banda"]:
        a(f"**Total ponderado: {r['total']}/4 · Banda: {r['banda']['nombre']}.** {r['banda']['descripcion']}")
    elif r["total"] is not None:
        if r["criterios"].get("T2", {}).get("valor") is None:
            a(f"**Total provisional: {r['total']}/4 · Banda no concluyente: falta T2.**")
        else:
            a(f"**Total provisional: {r['total']}/4 · Banda no concluyente (cobertura insuficiente).**")
    else:
        a("**Sin datos suficientes para una puntuación global.**")
    a("")

    if con_evidencias and r["modo"] == "imagen":
        con_ev = [(cid, c) for cid, c in r["criterios"].items() if c["bloque"] in ("T", "L") and c["evidencia"]]
        if con_ev:
            n += 1
            a(f"## {n}. Anexo: evidencias de la lectura")
            a("")
            for cid, c in con_ev:
                a(f"- **{cid} · {c['nombre']} ({_fmt(c['valor'])}/4):** {c['evidencia']}")
            a("")

    if r.get("confirmaciones"):
        n += 1
        a(f"## {n}. Qué necesita tu confirmación")
        a("")
        for item in r["confirmaciones"]:
            a(f"- {item}")
        a("")

    n += 1
    a(f"## {n}. Alcance y confianza")
    a("")
    clave_confianza = r["confianza"].replace("-", "_")
    a(f"- **Confianza:** {r['confianza']} — {rubrica['confianza'][clave_confianza]}")
    if r["ajustes_sin_imagen"]:
        a("- **Ajustes por falta de imagen:** " + "; ".join(r["ajustes_sin_imagen"]) + ".")
    for aviso in r["avisos"]:
        a(f"- {aviso}")
    a("")
    a(f"> {r['nota_alcance']}")
    a("")
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Self-test
# --------------------------------------------------------------------------- #
def self_test(rubrica: dict) -> int:
    base = plantilla()
    base.update({
        "meta": {"alias": "T1", "fecha": "2026-11-16", "algoritmo": "ARL", "duracion_min": 80, "nivel": "usuario_basico"},
        "modo": "imagen",
        "observaciones": [
            "El círculo central mide unos 6 cm y está rodeado por 4 cm de blanco.",
            "Ocho cruces sin redondear en el cuadrante inferior izquierdo; en el resto hay tres.",
            "El borde derecho queda limpio: ninguna línea lo alcanza.",
            "Dos grupos de azul en la base, separados por una franja blanca.",
            "El ocre aparece solo en la figura central.",
        ],
        "supuesto": "Puedo pedir con calma y sin justificarme.",
        "pre": {"suds": 7, "tension": 6, "claridad": 3, "tema_1_0": "Me bloqueo al pedir un aumento"},
        "post": {"suds": 3, "tension": 2, "claridad": 7, "tema_2_0": "Puedo preparar la conversación por escrito"},
        "tecnica": {"fuente": "imagen", "T1": 3, "T2": 3, "T3": 3, "T4": 3, "T5": 2},
        "lectura": {"L1": 3, "L2": 3, "L3": 2, "L4": 3},
        "proceso": {"P1": 4, "P2": 3, "P3": 3},
        "integracion": {"I1": 3, "I2": 3, "I3": 3},
        "evidencias": {cid: "observación" for cid in ("T1", "T2", "T3", "T4", "T5", "L1", "L2", "L3", "L4")},
        "imagen": {"calidad": "buena", "consentimiento": True},
        "reflexion": {"micro_accion": "Escribir el guion", "fecha_revision": "2026-11-19"},
        "lectura_texto": "La catarsis se concentra en la izquierda y el borde derecho queda limpio; el círculo central contiene el tema y el cuadrado sostiene la base. La lectura es que el bloqueo se vive desde el cuerpo y la historia, mientras el proyecto queda por ocupar.",
    })
    ok = 0
    total = 0

    def check(nombre, condicion):
        nonlocal ok, total
        total += 1
        if condicion:
            ok += 1
        print(f"[{'OK' if condicion else 'FAIL'}] {nombre}")

    check("validación de la sesión base", validar(base, rubrica) == [])
    r = evaluar(base, rubrica)
    check("total y banda", r["total"] is not None and r["banda"] is not None and 2.5 <= r["total"] <= 3.5)
    check("lectura sintética presente", bool(r["lectura_sintetica"]) and len(r["lectura_detalle"]) == 4)
    md = informe_markdown(base, r, rubrica)
    check("informe incluye lectura", "Lectura del dibujo" in md and "Síntesis" in md)
    check("informe muestra la prueba de visión", "Lo que veo" in md and "6 cm" in md)
    check("confianza media-alta", r["confianza"] == "media-alta")

    sin_obs = copy.deepcopy(base)
    sin_obs["observaciones"] = []
    r_so = evaluar(sin_obs, rubrica)
    md_so = informe_markdown(sin_obs, r_so, rubrica)
    check("imagen sin observaciones baja a insuficiente", r_so["confianza"] == "insuficiente")
    check("imagen sin observaciones pide completar", r_so["recomendacion"]["clave"] == "completar_datos")
    check("imagen sin observaciones avisa", any("prueba de visión" in a for a in r_so["avisos"]))
    check("imagen sin observaciones lo dice en el informe", "Falta la prueba de visión" in md_so)

    auto = copy.deepcopy(base)
    auto["modo"] = "autoinforme"
    auto["tecnica"] = {"fuente": "autoinforme", "T1": 4, "T2": 4, "T3": 4, "T4": 4, "T5": 4}
    auto["evidencias"] = {}
    auto.pop("imagen", None)
    r_auto = evaluar(auto, rubrica)
    md_auto = informe_markdown(auto, r_auto, rubrica)
    check("autoinforme con tope 3", all(r_auto["criterios"][f"T{i}"]["valor"] == 3 for i in range(1, 6)))
    check("autoinforme atribuye la lectura", "descripción" in md_auto.lower() and r_auto["confianza"] == "limitada")
    check("autoinforme con 5 ajustes", len(r_auto["ajustes_sin_imagen"]) == 5)
    check("autoinforme pide confirmación", "Qué necesita tu confirmación" in md_auto and "envíame una foto" in md_auto)
    check("lectura con imagen no añade descargo fijo", "Qué necesita tu confirmación" not in md)

    crisis = copy.deepcopy(base)
    crisis["cuidado"] = {"nota": "La persona estaba muy angustiada; se bajó el ritmo y se siguió acompañando.", "segunda_opinion": True}
    r_crisis = evaluar(crisis, rubrica)
    md_crisis = informe_markdown(crisis, r_crisis, rubrica)
    check("crisis acompaña y mantiene la lectura", r_crisis["total"] is not None and bool(r_crisis["cuidado"]["nota"]))
    check("crisis incluye segunda opinión", "Cuidado y acompañamiento" in md_crisis and "segunda opinión" in md_crisis.lower() and "Lectura del dibujo" in md_crisis)

    menor = copy.deepcopy(base)
    menor["cuidado"] = {"nota": "Se sugirió que un adulto de confianza acompañara; la persona decidió continuar.", "segunda_opinion": False}
    r_menor = evaluar(menor, rubrica)
    md_menor = informe_markdown(menor, r_menor, rubrica)
    check("menor sugiere adulto sin bloquear", "adulto" in md_menor.lower() and r_menor["total"] is not None)

    sin_t2 = copy.deepcopy(base)
    sin_t2["tecnica"]["T2"] = None
    sin_t2["evidencias"].pop("T2", None)
    r_sin_t2 = evaluar(sin_t2, rubrica)
    md_sin_t2 = informe_markdown(sin_t2, r_sin_t2, rubrica)
    check("T2 nulo deja banda provisional", r_sin_t2["banda"] is None and r_sin_t2["parcial"] and "falta T2" in md_sin_t2)

    sin_ev = copy.deepcopy(base)
    sin_ev["evidencias"] = {}
    check("imagen exige evidencia", any("Falta evidencia" in e for e in validar(sin_ev, rubrica)))

    sin_consent = copy.deepcopy(base)
    sin_consent["imagen"]["consentimiento"] = False
    check("imagen exige consentimiento", any("consentimiento" in e.lower() for e in validar(sin_consent, rubrica)))

    mala = copy.deepcopy(base)
    mala["imagen"]["calidad"] = "insuficiente"
    check("calidad insuficiente se rechaza", any("insuficiente" in e for e in validar(mala, rubrica)))

    redondeo = copy.deepcopy(base)
    redondeo["tecnica"]["T2"] = 0
    r_red = evaluar(redondeo, rubrica)
    check("T2 0 pide redondeo", r_red["recomendacion"]["clave"] == "redondeo")

    lectura_baja = copy.deepcopy(base)
    lectura_baja["tecnica"] = {"fuente": "imagen", "T1": 4, "T2": 4, "T3": 4, "T4": 4, "T5": 4}
    lectura_baja["lectura"] = {"L1": 0, "L2": 0, "L3": 0, "L4": 0}
    lectura_baja["proceso"] = {"P1": 4, "P2": 4, "P3": 4}
    lectura_baja["integracion"] = {"I1": 4, "I2": 4, "I3": 4}
    r_lb = evaluar(lectura_baja, rubrica)
    check("lectura baja pide profundizar", r_lb["recomendacion"]["clave"] == "profundizar_lectura")

    incompleta = copy.deepcopy(base)
    incompleta["tecnica"]["T3"] = None
    incompleta["tecnica"]["T4"] = None
    incompleta["evidencias"].pop("T3", None)
    incompleta["evidencias"].pop("T4", None)
    incompleta["lectura"]["L2"] = None
    incompleta["evidencias"].pop("L2", None)
    r_inc = evaluar(incompleta, rubrica)
    check("bloques incompletos", r_inc["parcial"] and r_inc["confianza"] == "insuficiente")

    plantilla_ok = plantilla()
    check("plantilla con 15 criterios", all(k in plantilla_ok["tecnica"] for k in ("T1", "T2", "T3", "T4", "T5")) and all(k in plantilla_ok["lectura"] for k in ("L1", "L2", "L3", "L4")) and all(k in plantilla_ok["proceso"] for k in ("P1", "P2", "P3")) and all(k in plantilla_ok["integracion"] for k in ("I1", "I2", "I3")))

    # CLI: JSON malformado, BOM/UTF-16, colisión de rutas.
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        fh.write("esto no es json")
        bad = fh.name
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            code_bad = main(["--entrada", bad])
    except Exception:
        code_bad = None
    finally:
        Path(bad).unlink(missing_ok=True)
    check("JSON malformado devuelve error", code_bad == 2)

    with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as fh:
        fh.write(json.dumps(base, ensure_ascii=False).encode("utf-16"))
        utf16 = fh.name
    try:
        check("lee UTF-16", _leer_json(Path(utf16))["meta"]["alias"] == "T1")
    finally:
        Path(utf16).unlink(missing_ok=True)

    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
        json.dump(base, fh, ensure_ascii=False)
        path = fh.name
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            code_col = main(["--entrada", path, "--salida", path])
    except Exception:
        code_col = None
    finally:
        Path(path).unlink(missing_ok=True)
    check("rechaza salida igual a entrada", code_col == 2)

    print(f"\n{ok}/{total} comprobaciones superadas.")
    return 0 if ok == total else 1


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _leer_json(ruta: Path) -> dict:
    """Lee JSON en UTF-8, UTF-8 con BOM o UTF-16."""
    data = ruta.read_bytes()
    if data.startswith(b"\xff\xfe") or data.startswith(b"\xfe\xff"):
        texto = data.decode("utf-16")
    elif data.startswith(b"\xef\xbb\xbf"):
        texto = data.decode("utf-8-sig")
    else:
        texto = data.decode("utf-8")
    return json.loads(texto)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Lee y evalúa una sesión de neurografía.")
    p.add_argument("--entrada", help="JSON de sesión")
    p.add_argument("--salida", help="Informe Markdown")
    p.add_argument("--json", dest="salida_json", help="Resultados JSON")
    p.add_argument("--rubrica", default=str(RUBRICA_DEFECTO), help="Ruta a rubrica.json")
    p.add_argument("--plantilla", action="store_true", help="Imprime la plantilla")
    p.add_argument("--sin-evidencias", action="store_true", help="Omite evidencias en el informe")
    p.add_argument("--self-test", action="store_true", help="Ejecuta comprobaciones")
    args = p.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    if args.plantilla:
        print(json.dumps(plantilla(), ensure_ascii=False, indent=2))
        return 0

    try:
        rubrica = cargar_rubrica(Path(args.rubrica))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"No se pudo leer la rúbrica: {exc}", file=sys.stderr)
        return 2

    if args.self_test:
        return self_test(rubrica)
    if not args.entrada:
        p.error("falta --entrada (o usa --plantilla / --self-test)")

    entrada = Path(args.entrada).resolve()
    if args.salida and Path(args.salida).resolve() == entrada:
        print("'--salida' no puede ser la misma ruta que '--entrada'.", file=sys.stderr)
        return 2
    if args.salida_json and Path(args.salida_json).resolve() == entrada:
        print("'--json' no puede ser la misma ruta que '--entrada'.", file=sys.stderr)
        return 2
    if args.salida and args.salida_json and Path(args.salida).resolve() == Path(args.salida_json).resolve():
        print("'--salida' y '--json' no pueden ser la misma ruta.", file=sys.stderr)
        return 2

    try:
        sesion = _leer_json(entrada)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"No se pudo leer la sesión: {exc}", file=sys.stderr)
        return 2

    errores = validar(sesion, rubrica)
    if errores:
        print("Errores en la sesión:", file=sys.stderr)
        for e in errores:
            print(f"  - {e}", file=sys.stderr)
        return 2

    r = evaluar(sesion, rubrica)
    if args.sin_evidencias:
        for c in r["criterios"].values():
            c["evidencia"] = ""
        for f in r["fortalezas"]:
            f["evidencia"] = ""
        for x in r["lectura_detalle"]:
            x["evidencia"] = ""
        r["evidencias_redactadas"] = True
    md = informe_markdown(sesion, r, rubrica, con_evidencias=not args.sin_evidencias)

    try:
        if args.salida:
            Path(args.salida).write_text(md, encoding="utf-8")
            print(f"Informe escrito en {args.salida}")
        else:
            print(md)
        if args.salida_json:
            Path(args.salida_json).write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"Resultados escritos en {args.salida_json}")
    except OSError as exc:
        print(f"No se pudo escribir la salida: {exc}", file=sys.stderr)
        return 2

    resumen = (
        f"Resumen: total={r['total']} banda={(r['banda'] or {}).get('nombre')} "
        f"confianza={r['confianza']} recomendacion={r['recomendacion']['clave']} "
        f"cuidado_nota={bool(r['cuidado']['nota'])} segunda_opinion={r['cuidado']['segunda_opinion']}"
    )
    if args.salida:
        print(resumen)
    else:
        print(resumen, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
