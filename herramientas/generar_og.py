#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera assets/og.png (1200x630) para aponym.cl con el monograma nuevo.

Uso:  python herramientas\\generar_og.py

Solo Pillow. Lee las fuentes locales (assets/fonts), el icono (assets/icono.png)
y los minilogos difuminados (assets/minilogo-blur-md.png). Determinista.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
FUENTES = ASSETS / "fonts"
SALIDA = ASSETS / "og.png"

W, H = 1200, 630
ESC = 2  # se dibuja a 2x y se reduce con LANCZOS

TINTA = (19, 32, 42)
TINTA_SUAVE = (30, 49, 64)
GRIS = (75, 86, 97)
AZUL = (61, 90, 104)
PAPEL = (236, 235, 231)


def _fuente(nombre: str, tam: int, ejes: list[float]) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FUENTES / nombre), tam * ESC)
    try:
        f.set_variation_by_axes(ejes)
    except Exception:
        pass
    return f


def inter(tam: int, peso: int = 400) -> ImageFont.FreeTypeFont:
    return _fuente("inter-latin-wght-normal.woff2", tam, [peso])


def newsreader(tam: int, peso: int = 430, opsz: int = 72) -> ImageFont.FreeTypeFont:
    return _fuente("newsreader-latin-opsz-normal.woff2", tam, [peso, opsz])


def s(v: int) -> int:
    return round(v * ESC)


def tracked(draw: ImageDraw.ImageDraw, xy, texto: str, font, fill, tracking: float):
    x, y = xy
    for ch in texto:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking * ESC


def main() -> int:
    lienzo = Image.new("RGB", (s(W), s(H)), PAPEL)

    # fondo: degradado diagonal suave + minilogos difuminados tenues a la derecha
    grad = Image.new("RGB", (s(W), s(H)), PAPEL)
    gd = ImageDraw.Draw(grad)
    for i in range(s(H)):
        t = i / max(1, s(H) - 1)
        r = round(240 - 9 * t)
        g = round(239 - 5 * t)
        b = round(234 + 4 * t)
        gd.line([(0, i), (s(W), i)], fill=(r, g, b))
    lienzo = grad

    blur = Image.open(ASSETS / "minilogo-blur-md.png").convert("RGBA")
    for (x, y, ancho, alfa, rot) in [
        (s(760), s(-70), s(520), 24, 14),
        (s(1000), s(300), s(430), 30, -12),
        (s(640), s(430), s(330), 18, 8),
    ]:
        pieza = blur.resize((ancho, round(ancho * blur.height / blur.width)), Image.Resampling.LANCZOS)
        if rot:
            pieza = pieza.rotate(rot, expand=True, resample=Image.Resampling.BICUBIC)
        a = pieza.getchannel("A").point(lambda v: round(v * alfa / 255))
        pieza.putalpha(a)
        lienzo.paste(pieza, (x, y), pieza)

    d = ImageDraw.Draw(lienzo)

    # linea de acento
    d.rectangle([s(84), s(78), s(84) + s(58), s(78) + s(4)], fill=AZUL)

    # cejilla
    tracked(d, (s(84), s(104)),
            "SEUDONIMIZACIÓN LOCAL PARA DOCUMENTOS CON DATOS PERSONALES",
            inter(19, 600), GRIS, 1.4)

    # titular
    f_tit = newsreader(124, 430, 72)
    d.text((s(78), s(150)), "El nombre", font=f_tit, fill=TINTA)
    d.text((s(78), s(262)), "no viaja.", font=f_tit, fill=TINTA)

    # bajada
    f_sub = inter(27, 400)
    d.text((s(84), s(426)), "Reemplaza nombres, RUT, domicilios y datos", font=f_sub, fill=TINTA_SUAVE)
    d.text((s(84), s(464)), "identificatorios antes de usar una IA.", font=f_sub, fill=TINTA_SUAVE)

    # pie
    f_pie = inter(20, 500)
    d.text((s(84), s(548)), "APONYM  ·  Windows  ·  sin conexión", font=f_pie, fill=GRIS)

    # icono (placa oscura con el monograma) con sombra suave
    icono = Image.open(ASSETS / "icono.png").convert("RGBA")
    lado = 330
    icono = icono.resize((lado * ESC, lado * ESC), Image.Resampling.LANCZOS)
    ix, iy = 790, 150
    sombra = Image.new("RGBA", (s(W), s(H)), (0, 0, 0, 0))
    sombra_alfa = icono.getchannel("A").point(lambda v: round(v * 0.26))
    sombra_pieza = Image.new("RGBA", icono.size, (19, 32, 42, 0))
    sombra_pieza.putalpha(sombra_alfa)
    sombra.paste(sombra_pieza, (s(ix), s(iy + 20)), sombra_pieza)
    sombra = sombra.filter(ImageFilter.GaussianBlur(26 * ESC))
    lienzo.paste(sombra, (0, 0), sombra)
    lienzo.paste(icono, (s(ix), s(iy)), icono)

    final = lienzo.resize((W, H), Image.Resampling.LANCZOS)
    final.save(SALIDA, format="PNG", optimize=True)
    print(f"[OK] {SALIDA.name}: {final.size} {SALIDA.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
