#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera eula.html a partir de docs/EULA.md del repo del producto.

Uso:  python herramientas\\eula_html.py
No editar eula.html a mano: se regenera.

El resultado es un documento editorial vertical con indice lateral fijo
(sticky) en escritorio y una columna legible en movil.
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

PLANTILLA = """<!DOCTYPE html>
<html lang="es-CL">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Condiciones de uso - APONYM</title>
  <meta name="description" content="Condiciones de uso de APONYM.">
  <link rel="icon" href="assets/icono.png" sizes="256x256">
  <link rel="stylesheet" href="estilos.css">
</head>
<body>

  <a class="saltar" href="#eula">Saltar al contenido</a>

  <header class="cabecera">
    <div class="cabecera__fila">
      <a class="marca" href="index.html" aria-label="APONYM, volver al inicio">
        <img class="marca__oscuro" src="assets/logo-header.png" alt="APONYM" width="170" height="47">
      </a>
      <nav class="nav" aria-label="Sitio">
        <a href="index.html">Volver al inicio</a>
      </nav>
    </div>
  </header>

  <main id="eula" class="legal-pagina contenedor" aria-label="Condiciones de uso de APONYM">
    <header class="legal-encabezado">
%%ENCABEZADO%%
    </header>

    <div class="legal-layout">
      <aside class="legal-indice" aria-label="Índice de secciones">
        <p class="legal-indice__titulo">Contenido</p>
        <ol>
%%INDICE%%
        </ol>
      </aside>

      <div class="legal-cuerpo">
%%SECCIONES%%
        <a class="volver" href="index.html">← Volver al inicio</a>
      </div>
    </div>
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

  <script src="vendor/gsap.min.js" defer></script>
  <script src="vendor/ScrollTrigger.min.js" defer></script>
  <script src="app.js" defer></script>
</body>
</html>
"""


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
    """Devuelve (titulo, intro, secciones) con parrafos y listas ya unidos."""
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


def maquetar_documento(titulo: str, intro, secciones) -> tuple[str, str, str]:
    encabezado = "      <h1>" + _limpia(titulo) + "</h1>"
    if intro:
        encabezado += "\n" + bloques_html(intro, "      ")

    indice_items: list[str] = []
    secciones_html: list[str] = []
    for i, seccion in enumerate(secciones):
        sec_id = f"v{i + 2}"
        titulo_sec = _limpia(seccion["titulo"])
        indice_items.append(f'          <li><a href="#{sec_id}">{titulo_sec}</a></li>')
        cuerpo = f'          <h2>{titulo_sec}</h2>'
        if seccion["bloques"]:
            cuerpo += "\n" + bloques_html(seccion["bloques"], "          ")
        secciones_html.append(
            f'        <section class="legal-seccion" id="{sec_id}">\n'
            f"{cuerpo}\n"
            f"        </section>"
        )

    return encabezado, "\n".join(indice_items), "\n\n".join(secciones_html)


def main() -> int:
    eula_md = _buscar_eula()
    if eula_md is None:
        print("[ERROR] No encuentro EULA.md. Define APONYM_EULA_MD o revisa la ruta del producto.")
        return 1
    titulo, intro, secciones = parsear(eula_md.read_text(encoding="utf-8"))
    if not titulo or not secciones:
        print("[ERROR] El EULA.md no tiene titulo o secciones '## '.")
        return 1
    encabezado, indice, cuerpo = maquetar_documento(titulo, intro, secciones)
    salida = (
        PLANTILLA.replace("%%ENCABEZADO%%", encabezado)
        .replace("%%INDICE%%", indice)
        .replace("%%SECCIONES%%", cuerpo)
    )
    salida = sanear_tipografia(salida)
    restantes = [c for c in PROHIBIDOS if c in salida]
    if restantes:
        print("[ERROR] Quedaron caracteres prohibidos: " + " ".join(f"U+{ord(c):04X}" for c in restantes))
        return 1
    SALIDA.write_text(salida, encoding="utf-8", newline="\n")
    print(f"[OK] {SALIDA}")
    print(f"[OK] EULA: {eula_md}")
    print(f"[OK] Secciones: {len(secciones)} con indice lateral fijo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
