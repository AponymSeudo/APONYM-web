#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera eula.html a partir de docs/EULA.md del repo del producto.

Uso:  python herramientas\\eula_html.py
No editar eula.html a mano: se regenera.

El resultado es un carril de 10 vinetas (portada + una por cada seccion "## ")
con el mismo formato que la portada: en escritorio se desliza en horizontal
con peek y en movil queda como documento vertical.
"""
import html
import os
import re
import sys
from pathlib import Path

RAIZ_SITIO = Path(__file__).resolve().parent.parent
SALIDA = RAIZ_SITIO / "eula.html"

PROHIBIDOS = "\u2013\u2014\u201c\u201d\u2018\u2019\u2026\u00ab\u00bb\u00a0"
REEMPLAZOS = str.maketrans({
    "\u2013": "-",
    "\u2014": "-",
    "\u201c": '"',
    "\u201d": '"',
    "\u2018": "'",
    "\u2019": "'",
    "\u2026": "...",
    "\u00ab": '"',
    "\u00bb": '"',
    "\u00a0": " ",
})

ESTILO = """
    body { --barra-inicio: %%BARRA%%; }
    .legal-bloque { max-width: 760px; margin: 0 auto; padding: 40px 24px 0; }
    .vineta--legal:first-child .legal-bloque { padding-top: 56px; }
    .vineta--legal:last-child .legal-bloque { padding-bottom: 88px; }
    .legal-bloque h1 { font-family: var(--serif); font-weight: 400; font-size: clamp(30px, 7vw, 42px); line-height: 1.08; letter-spacing: -0.01em; margin: 0 0 10px; }
    .legal-bloque h2 { font-family: var(--serif); font-weight: 400; font-size: clamp(22px, 5vw, 28px); line-height: 1.16; margin: 0 0 12px; }
    .legal-bloque p, .legal-bloque li { color: var(--tinta-suave); }
    .legal-bloque p { margin: 0 0 14px; }
    .legal-bloque p:last-child { margin-bottom: 0; }
    .legal-bloque ul { margin: 0 0 14px; padding-left: 20px; }
    .legal-bloque ul:last-child { margin-bottom: 0; }
    .legal-bloque li { margin: 0 0 10px; }
    .legal-bloque li:last-child { margin-bottom: 0; }
    .legal-bloque p.legal__sub { color: var(--muted); font-size: 14px; margin-bottom: 18px; }
    .legal-bloque p.legal__meta { font-size: 14px; color: var(--muted); }
    .legal-bloque p.legal__nota { color: var(--muted); }
    .volver { display: inline-flex; align-items: center; min-height: 44px; margin-top: 22px; font-size: 14px; color: var(--muted); }
    @media (min-width: 901px) {
      .vineta--legal .vineta__panel .legal-bloque { max-width: 960px; margin-left: auto; margin-right: auto; padding: 0 var(--panel-pad); }
      .legal-bloque h1 { font-size: clamp(34px, 3.4vw, 48px); margin-bottom: 14px; }
      .legal-bloque h2 { font-size: clamp(24px, 2.3vw, 30px); margin-bottom: 16px; }
      .legal-bloque p { font-size: 17px; line-height: 1.65; margin-bottom: 16px; }
      .legal-bloque ul { padding-left: 22px; margin-bottom: 16px; }
      .legal-bloque li { font-size: 17px; line-height: 1.6; margin-bottom: 12px; }
      .legal-bloque p.legal__sub { margin-bottom: 22px; }
      .volver { margin-top: 24px; }
    }
    @media (min-width: 901px) and (max-height: 800px) {
      .legal-bloque h1 { font-size: 32px; margin-bottom: 10px; }
      .legal-bloque h2 { font-size: 24px; margin-bottom: 12px; }
      .legal-bloque p { font-size: 15.5px; line-height: 1.55; margin-bottom: 12px; }
      .legal-bloque li { font-size: 15.5px; line-height: 1.5; margin-bottom: 8px; }
      .legal-bloque p.legal__sub { margin-bottom: 12px; }
    }
"""

PLANTILLA = """<!DOCTYPE html>
<html lang="es-CL">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Condiciones de uso - APONYM</title>
  <meta name="description" content="Condiciones de uso de APONYM.">
  <link rel="icon" href="assets/icono.png" sizes="256x256">
  <link rel="stylesheet" href="estilos.css">
  <style>%%ESTILO%%  </style>
</head>
<body>

  <a class="saltar" href="#v1">Saltar al contenido</a>

  <header class="cabecera">
    <div class="contenedor cabecera__fila">
      <a class="marca" href="index.html" aria-label="APONYM, volver al inicio">
        <img src="assets/logo-header.png" alt="APONYM" width="170" height="47">
      </a>
      <nav class="nav" aria-label="Sitio">
        <a href="index.html">Volver al inicio</a>
      </nav>
    </div>
  </header>

  <main id="eula" class="carril" tabindex="0" aria-label="Condiciones de uso de APONYM">
%%VINETAS%%
  </main>

  <footer class="pie">
    <div class="contenedor pie__fila">
      <img src="assets/logo-claro.png" alt="APONYM" width="140" height="39">
      <nav class="pie__nav" aria-label="Legal">
        <a href="privacidad.html">Privacidad</a>
        <a href="eula.html">Condiciones de uso</a>
        <a href="mailto:dpintovillaseca@gmail.com">Contacto</a>
      </nav>
      <p class="pie__legal">© 2026 APONYM · Hecho en Chile</p>
    </div>
  </footer>

  <script src="carril.js" defer></script>
</body>
</html>
"""

FLECHA_IZQ = "M15 5l-7 7 7 7"
FLECHA_DER = "M9 5l7 7-7 7"


def _limpia(texto: str) -> str:
    texto = html.escape(texto.strip(), quote=False)
    texto = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texto)
    texto = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", texto)
    return texto


def sanear_tipografia(texto: str) -> str:
    """Reemplaza la tipografia que el sitio no admite por equivalentes rectos."""
    return texto.translate(REEMPLAZOS)


def _buscar_eula() -> Path | None:
    """Busca EULA.md en la ubicacion actual del producto o en la anterior."""
    candidatos = []
    if os.environ.get("APONYM_EULA_MD"):
        candidatos.append(Path(os.environ["APONYM_EULA_MD"]))
    candidatos.extend([
        RAIZ_SITIO.parent / "ANONIMIZADOR" / "docs" / "EULA.md",
        RAIZ_SITIO.parent.parent / "ANONIMIZADOR" / "docs" / "EULA.md",
    ])
    for candidato in candidatos:
        if candidato.is_file():
            return candidato
    return None


def parsear(md: str):
    """Devuelve (titulo, intro, secciones) con parrafos y listas ya unidos.

    Junta las lineas de continuacion antes de convertirlas: el markdown del
    EULA corta parrafos y negritas en varias lineas.
    """
    titulo = ""
    intro: list[tuple[str, object]] = []
    secciones: list[dict] = []
    actual = None
    parrafo: list[str] = []
    lista: list[str] = []

    def destino():
        return actual["bloques"] if actual else intro

    def cerrar_parrafo():
        if parrafo:
            texto = " ".join(parrafo).strip()
            if texto:
                destino().append(("p", texto))
            parrafo.clear()

    def cerrar_lista():
        if lista:
            destino().append(("ul", list(lista)))
            lista.clear()

    for linea in md.splitlines():
        limpia = linea.strip()
        if not limpia:
            cerrar_parrafo()
            cerrar_lista()
            continue
        if re.fullmatch(r"-{3,}", limpia):
            cerrar_parrafo()
            cerrar_lista()
            continue
        if limpia.startswith("# "):
            cerrar_parrafo()
            cerrar_lista()
            titulo = limpia[2:].strip()
            continue
        if limpia.startswith("## "):
            cerrar_parrafo()
            cerrar_lista()
            actual = {"titulo": limpia[3:].strip(), "bloques": []}
            secciones.append(actual)
            continue
        if limpia.startswith("**") and limpia.endswith("**") and len(limpia) < 100:
            # Linea de version en negrita sola: va como parrafo propio aunque
            # no tenga linea en blanco debajo.
            cerrar_parrafo()
            cerrar_lista()
            destino().append(("p", limpia))
            continue
        if limpia.startswith("- "):
            cerrar_parrafo()
            lista.append(limpia[2:].strip())
            continue
        if lista and (linea.startswith(" ") or linea.startswith("\t")):
            lista[-1] += " " + limpia
            continue
        if lista:
            cerrar_lista()
        parrafo.append(limpia)

    cerrar_parrafo()
    cerrar_lista()
    return titulo, intro, secciones


def bloques_html(bloques, sangria: str) -> str:
    salida: list[str] = []
    for tipo, dato in bloques:
        if tipo == "ul":
            salida.append(sangria + "<ul>")
            for item in dato:
                salida.append(sangria + "  <li>" + _limpia(item) + "</li>")
            salida.append(sangria + "</ul>")
            continue
        texto = str(dato).strip()
        if re.fullmatch(r"\*\*[^*]+\*\*", texto) and len(texto) < 100:
            salida.append(sangria + '<p class="legal__sub">' + _limpia(texto) + "</p>")
        elif re.fullmatch(r"\*[^*]+\*", texto):
            salida.append(sangria + '<p class="legal__nota">' + _limpia(texto) + "</p>")
        elif texto.lower().startswith("titular:"):
            salida.append(sangria + '<p class="legal__meta">' + _limpia(texto) + "</p>")
        else:
            salida.append(sangria + "<p>" + _limpia(texto) + "</p>")
    return "\n".join(salida)


def _etiqueta(texto: str) -> str:
    return html.escape(sanear_tipografia(texto), quote=True)


def _control(href: str, direccion: str, etiqueta: str, flecha: str) -> str:
    return (
        f'          <a class="vineta__control" href="{href}" '
        f'aria-label="Viñeta {direccion}: {_etiqueta(etiqueta)}">\n'
        f'            <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" '
        f'focusable="false"><path d="{flecha}" fill="none" stroke="currentColor" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>\n'
        f"          </a>"
    )


def maquetar_vinetas(titulo: str, intro, secciones) -> tuple[str, int]:
    etiquetas = ["Portada"] + [s["titulo"] for s in secciones]
    total = len(etiquetas)
    partes: list[str] = []
    for i in range(total):
        numero = i + 1
        es_portada = i == 0
        if es_portada:
            cuerpo = "          <h1>" + _limpia(titulo) + "</h1>"
            if intro:
                cuerpo += "\n" + bloques_html(intro, "          ")
        else:
            seccion = secciones[i - 1]
            cuerpo = "          <h2>" + _limpia(seccion["titulo"]) + "</h2>"
            if seccion["bloques"]:
                cuerpo += "\n" + bloques_html(seccion["bloques"], "          ")
        if i == total - 1:
            cuerpo += (
                '\n          <a class="volver" href="index.html">← Volver al inicio</a>'
            )
        controles: list[str] = []
        if i > 0:
            controles.append(_control(f"#v{i}", "anterior", etiquetas[i - 1], FLECHA_IZQ))
        if i < total - 1:
            controles.append(_control(f"#v{i + 2}", "siguiente", etiquetas[i + 1], FLECHA_DER))
        partes.append(
            f'    <section class="vineta vineta--legal" id="v{numero}" '
            f'aria-label="{_etiqueta(etiquetas[i])}">\n'
            f'      <div class="vineta__panel">\n'
            f'        <div class="legal-bloque">\n'
            f"{cuerpo}\n"
            f"        </div>\n\n"
            f'        <div class="vineta__controles">\n'
            + "\n".join(controles)
            + "\n        </div>\n      </div>\n    </section>"
        )
    return "\n\n".join(partes), total


def main() -> int:
    eula_md = _buscar_eula()
    if eula_md is None:
        print("[ERROR] No encuentro EULA.md. Define APONYM_EULA_MD o revisa la ruta del producto.")
        return 1
    titulo, intro, secciones = parsear(eula_md.read_text(encoding="utf-8"))
    if not titulo or not secciones:
        print("[ERROR] El EULA.md no tiene titulo o secciones '## '.")
        return 1
    vinetas, total = maquetar_vinetas(titulo, intro, secciones)
    barra = f"{1 / total:.4f}".rstrip("0").rstrip(".")
    salida = PLANTILLA.replace("%%VINETAS%%", vinetas).replace("%%ESTILO%%", ESTILO)
    salida = salida.replace("%%BARRA%%", barra)
    salida = sanear_tipografia(salida)
    restantes = [c for c in PROHIBIDOS if c in salida]
    if restantes:
        print("[ERROR] Quedaron caracteres prohibidos: " + " ".join(f"U+{ord(c):04X}" for c in restantes))
        return 1
    SALIDA.write_text(salida, encoding="utf-8", newline="\n")
    print(f"[OK] {SALIDA}")
    print(f"[OK] EULA: {eula_md}")
    print(f"[OK] Vinetas: {total} (portada + {len(secciones)} secciones)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
