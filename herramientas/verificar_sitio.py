#!/usr/bin/env python3
"""Verifica el sitio APONYM: enlaces, recursos externos, scripts y tipografia.

Uso:
    python herramientas/verificar_sitio.py

Sale con codigo 0 si todo esta en orden y 1 si hay fallos.
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
HTMLS = ["index.html", "privacidad.html", "eula.html", "404.html"]
PROHIBIDOS = "\u2013\u2014\u201c\u201d\u2018\u2019\u2026\u00ab\u00bb"
HTMLS_TIPOGRAFIA = ["index.html", "privacidad.html", "eula.html", "404.html"]
EXTERNOS_PERMITIDOS = ("https://aponym.cl", "https://wa.me", "mailto:", "tel:")
SCRIPT_PERMITIDO = "carril.js"


class Recolector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.enlaces = []
        self.recursos = []
        self.ids = set()
        self.scripts = []
        self.en_script = False
        self.manejadores = []

    def handle_starttag(self, tag, attrs):
        datos = dict(attrs)
        if tag == "script":
            self.scripts.append((datos, ""))
            self.en_script = True
        for nombre, valor in attrs:
            if nombre.lower().startswith("on") or (valor or "").strip().lower().startswith("javascript:"):
                self.manejadores.append(nombre)
        if datos.get("id"):
            self.ids.add(datos["id"])
        if tag == "a" and datos.get("href"):
            self.enlaces.append(datos["href"])
        if tag == "link" and datos.get("href"):
            self.recursos.append(("link", datos["href"]))
        if tag in ("img", "source", "video", "audio") and datos.get("src"):
            self.recursos.append((tag, datos["src"]))
        if tag == "source" and datos.get("srcset"):
            self.recursos.append((tag, datos["srcset"]))

    def handle_data(self, data):
        if self.en_script and self.scripts:
            atributos, cuerpo = self.scripts[-1]
            self.scripts[-1] = (atributos, cuerpo + data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.en_script = False


def revisar_html(nombre, errores):
    ruta = RAIZ / nombre
    if not ruta.exists():
        errores.append(f"Falta {nombre}")
        return

    texto = ruta.read_text(encoding="utf-8")
    parser = Recolector()
    parser.feed(texto)

    for atributos, cuerpo in parser.scripts:
        origen = atributos.get("src", "")
        if cuerpo.strip():
            errores.append(f"{nombre}: contiene <script> inline")
        if origen != SCRIPT_PERMITIDO:
            errores.append(f"{nombre}: script no permitido {origen or '(sin src)'}")
    for atributo in parser.manejadores:
        errores.append(f"{nombre}: atributo de script inline {atributo}")

    if nombre in HTMLS_TIPOGRAFIA:
        for caracter in PROHIBIDOS:
            if caracter in texto:
                errores.append(f"{nombre}: caracter prohibido U+{ord(caracter):04X}")

    for tipo, valor in parser.recursos:
        if valor.startswith(("http://", "https://", "//")):
            errores.append(f"{nombre}: recurso externo {tipo} {valor}")
        elif not valor.startswith(("data:", "#")):
            destino = (ruta.parent / valor).resolve()
            if not destino.exists():
                errores.append(f"{nombre}: recurso local inexistente {valor}")

    for enlace in parser.enlaces:
        if enlace.startswith("#"):
            if enlace[1:] and enlace[1:] not in parser.ids:
                errores.append(f"{nombre}: ancla inexistente {enlace}")
            continue
        if enlace.startswith(("mailto:", "tel:")):
            continue
        if enlace.startswith(("http://", "https://")):
            if nombre == "index.html" and not enlace.startswith(EXTERNOS_PERMITIDOS):
                errores.append(f"{nombre}: enlace externo no permitido {enlace}")
            continue
        destino = (ruta.parent / enlace).resolve()
        if not destino.exists():
            errores.append(f"{nombre}: enlace local inexistente {enlace}")


def revisar_css(errores):
    ruta = RAIZ / "estilos.css"
    if not ruta.exists():
        errores.append("Falta estilos.css")
        return
    texto = ruta.read_text(encoding="utf-8")
    if "@import" in texto:
        errores.append("estilos.css: contiene @import")
    if re.search(r"url\(\s*['\"]?https?://", texto):
        errores.append("estilos.css: contiene un recurso externo")


def main():
    errores = []
    for nombre in HTMLS:
        revisar_html(nombre, errores)
    revisar_css(errores)
    if not (RAIZ / SCRIPT_PERMITIDO).exists():
        errores.append(f"Falta {SCRIPT_PERMITIDO}")

    if errores:
        for error in errores:
            print(f"[FALLO] {error}")
        print(f"\n{len(errores)} problema(s).")
        return 1

    print(f"[OK] Sitio verificado: unico script local {SCRIPT_PERMITIDO}, sin scripts inline, sin recursos externos, enlaces y anclas validos.")
    print("[OK] Tipografia revisada en los cuatro HTML.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
