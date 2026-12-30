#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera los GIF animados y los posters PNG de los tres pasos de APONYM.

Uso:
    python herramientas/generar_gifs.py

Salida en assets/pasos/:
    paso-1-deja.gif / .png
    paso-2-seudonimiza.gif / .png
    paso-3-restaura.gif / .png

Cada cuadro se dibuja a 2x (1440x900) con las fuentes reales del sitio
(Newsreader, Inter, JetBrains Mono), se reduce a 720x450 con LANCZOS y se
cuantiza con una unica paleta fija aprendida de una hoja de contactos
(MEDIANCUT, sin dither). Solo usa Pillow y la biblioteca estandar.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
DIR_FUENTES = RAIZ / "assets" / "fonts"
DIR_SALIDA = RAIZ / "assets" / "pasos"

W, H = 720, 450
ESCALA = 2
CUADRO_MS = 80
COLORES_PALETA = 112
DURACION_MIN_MS, DURACION_MAX_MS = 5500, 6500
TOPE_GIF_KB, IDEAL_GIF_KB = 700, 650
TOPE_TOTAL_GIF_KB = int(1.8 * 1024)
TOPE_PNG_KB, IDEAL_PNG_KB = 120, 80

# Paleta "Azul de archivo"
FONDO = "#ECEBE7"
TINTA = "#13202A"
TINTA_SUAVE = "#1E3140"
GRIS = "#4B5661"
AZUL = "#3D5A68"
AZUL_PROFUNDO = "#223B47"
NIEBLA = "#DCE5E8"
HIELO = "#EDF2F4"
BEIGE = "#E2DCCD"
BLANCO = "#FFFFFF"
BORDE = "#B9BEC2"
BORDE_SUAVE = "#D3D1CB"
PLATA = "#8C9AA2"

_FICHEROS_FUENTE = {
    "serif": "newsreader-latin-opsz-normal.woff2",
    "sans": "inter-latin-wght-normal.woff2",
    "mono": "jetbrains-mono-latin-wght-normal.woff2",
}
_CACHE_FUENTES: dict[tuple, ImageFont.FreeTypeFont] = {}


def F(clase: str, tam: float, peso: float, opsz: float | None = None):
    """Fuente de la familia pedida, a tam en unidades de diseno (1x)."""
    px = int(round(tam * ESCALA))
    clave = (clase, px, round(float(peso), 1), None if opsz is None else round(float(opsz), 1))
    if clave in _CACHE_FUENTES:
        return _CACHE_FUENTES[clave]
    ruta = DIR_FUENTES / _FICHEROS_FUENTE[clase]
    fuente = ImageFont.truetype(str(ruta), px)
    if clase == "serif":
        opsz_real = opsz if opsz is not None else tam * 1.2
        fuente.set_variation_by_axes([float(peso), float(opsz_real)])
    else:
        fuente.set_variation_by_axes([float(peso)])
    _CACHE_FUENTES[clave] = fuente
    return fuente


class Dib:
    """Lienzo de 1440x900, o capa local, con coordenadas de diseno en 1x."""

    def __init__(self, fondo: str = FONDO, caja=None) -> None:
        if caja is None:
            self.ox, self.oy = 0.0, 0.0
            ancho, alto = W, H
        else:
            self.ox, self.oy, ancho, alto = caja
        self.im = Image.new("RGB", (round(ancho * ESCALA), round(alto * ESCALA)), fondo)
        self.d = ImageDraw.Draw(self.im)

    def _px(self, box):
        x0, y0, x1, y1 = box
        return (
            round((x0 - self.ox) * ESCALA),
            round((y0 - self.oy) * ESCALA),
            round((x1 - self.ox) * ESCALA) - 1,
            round((y1 - self.oy) * ESCALA) - 1,
        )

    def rrect(self, box, r=6, fill=None, outline=None, width=1.0):
        self.d.rounded_rectangle(
            self._px(box),
            radius=r * ESCALA,
            fill=fill,
            outline=outline,
            width=0 if outline is None else max(1, round(width * ESCALA)),
        )

    def rect(self, box, fill):
        self.d.rectangle(self._px(box), fill=fill)

    def line(self, p0, p1, fill, width=1.0):
        self.d.line(
            [
                ((p0[0] - self.ox) * ESCALA, (p0[1] - self.oy) * ESCALA),
                ((p1[0] - self.ox) * ESCALA, (p1[1] - self.oy) * ESCALA),
            ],
            fill=fill,
            width=max(1, round(width * ESCALA)),
        )

    def text(self, x, y, txt, fuente, fill, anchor="ls"):
        self.d.text(
            ((x - self.ox) * ESCALA, (y - self.oy) * ESCALA),
            txt,
            font=fuente,
            fill=fill,
            anchor=anchor,
        )

    def largo(self, txt, fuente):
        return self.d.textlength(txt, font=fuente) / ESCALA

    @staticmethod
    def alto_mayus(fuente):
        b = fuente.getbbox("H", anchor="ls")
        return (b[3] - b[1]) / ESCALA

    def base(self, yc, fuente):
        """Linea base para centrar verticalmente una linea de texto en yc."""
        return yc + self.alto_mayus(fuente) / 2

    def capa_rrect(self, box, r, fill, pintar, outline=None, width=1.2):
        """Pinta una capa recortada a un rectangulo redondeado y su borde."""
        x0 = round((box[0] - self.ox) * ESCALA)
        y0 = round((box[1] - self.oy) * ESCALA)
        x1 = round((box[2] - self.ox) * ESCALA)
        y1 = round((box[3] - self.oy) * ESCALA)
        w, h = x1 - x0, y1 - y0
        capa = Image.new("RGB", (w, h), fill)
        pintar(capa)
        mascara = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mascara).rounded_rectangle(
            (0, 0, w - 1, h - 1), radius=r * ESCALA, fill=255
        )
        self.im.paste(capa, (x0, y0), mascara)
        if outline is not None:
            self.rrect(box, r=r, outline=outline, width=width)

    def imprimir_en(self, destino, x, y):
        """Pega esta capa local sobre otro Dib, en coordenadas de diseno."""
        destino.im.paste(self.im, (round(x * ESCALA), round(y * ESCALA)))

    def final(self):
        return self.im.resize((W, H), Image.Resampling.LANCZOS)


def dashed_rrect(d: Dib, box, r, color, width=1.5, dash=8.0, gap=6.0):
    """Contorno punteado de un rectangulo redondeado."""
    x0, y0, x1, y1 = box
    h = width / 2.0
    xa, ya, xb, yb = x0 + h, y0 + h, x1 - h, y1 - h
    rr = max(0.0, r - h)
    pts: list[tuple[float, float]] = []

    def recta(px, py, qx, qy):
        dist = math.hypot(qx - px, qy - py)
        n = max(1, int(math.ceil(dist / 0.35)))
        for i in range(n + 1):
            t = i / n
            pts.append((px + (qx - px) * t, py + (qy - py) * t))

    def arco(cx, cy, a0, a1):
        n = max(2, int(math.ceil(abs(a1 - a0) * rr / 0.35)))
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))

    recta(xa + rr, ya, xb - rr, ya)
    arco(xb - rr, ya + rr, -math.pi / 2, 0.0)
    recta(xb, ya + rr, xb, yb - rr)
    arco(xb - rr, yb - rr, 0.0, math.pi / 2)
    recta(xb - rr, yb, xa + rr, yb)
    arco(xa + rr, yb - rr, math.pi / 2, math.pi)
    recta(xa, yb - rr, xa, ya + rr)
    arco(xa + rr, ya + rr, math.pi, 1.5 * math.pi)

    periodo = dash + gap
    tramos: list[list[tuple[float, float]]] = []
    actual: list[tuple[float, float]] = []
    s = 0.0
    prev = None
    for p in pts:
        if prev is not None:
            s += math.hypot(p[0] - prev[0], p[1] - prev[1])
        prev = p
        if (s % periodo) < dash:
            actual.append(p)
        elif actual:
            tramos.append(actual)
            actual = []
    if actual:
        tramos.append(actual)

    ancho_px = max(1, round(width * ESCALA))
    radio_px = width * ESCALA / 2.0
    for tramo in tramos:
        if len(tramo) < 2:
            continue
        d.d.line(
            [(px * ESCALA, py * ESCALA) for px, py in tramo],
            fill=color,
            width=ancho_px,
            joint="curve",
        )
        for px, py in (tramo[0], tramo[-1]):
            d.d.ellipse(
                (
                    px * ESCALA - radio_px,
                    py * ESCALA - radio_px,
                    px * ESCALA + radio_px,
                    py * ESCALA + radio_px,
                ),
                fill=color,
            )


# ---------------------------------------------------------------------------
# Piezas compartidas
# ---------------------------------------------------------------------------

def cabecera(d: Dib, numero: int, titulo: str):
    d.rrect((44, 30, 80, 66), r=4, fill=TINTA)
    fnum = F("sans", 18, 700)
    d.text(62, d.base(48, fnum), str(numero), fnum, BLANCO, anchor="ms")

    fcap = F("mono", 11.5, 550)
    cap = f"PASO {numero}/3"
    d.text(676, d.base(48, fcap), cap, fcap, GRIS, anchor="rs")

    disponible = 676 - d.largo(cap, fcap) - 22 - 94
    tam = 28.0
    ft = F("serif", tam, 540, opsz=46)
    while tam > 20.0 and d.largo(titulo, ft) > disponible:
        tam -= 0.5
        ft = F("serif", tam, 540, opsz=46)
    d.text(94, d.base(48, ft), titulo, ft, TINTA, anchor="ls")
    d.line((44, 84), (676, 84), BORDE_SUAVE, 1.0)


def _medidas_chip(d: Dib, etiqueta, nombre, tam_nombre=14.5):
    f_tag = F("mono", 10.5, 650)
    f_nom = F("mono", tam_nombre, 500)
    w_tag = d.largo(etiqueta, f_tag) + 14
    w = 13 + w_tag + 10 + d.largo(nombre, f_nom) + 13
    return w, w_tag, f_tag, f_nom


def chip_archivo(d: Dib, x, y, etiqueta, nombre, h=42, resaltado=False):
    w, w_tag, f_tag, f_nom = _medidas_chip(d, etiqueta, nombre)
    borde = AZUL if resaltado else BORDE
    grosor = 1.6 if resaltado else 1.2
    d.rrect((x, y, x + w, y + h), r=5, fill=BLANCO, outline=borde, width=grosor)
    th = 21.0
    ty = y + (h - th) / 2
    d.rrect((x + 13, ty, x + 13 + w_tag, ty + th), r=3, fill=NIEBLA)
    d.text(
        x + 13 + w_tag / 2,
        d.base(ty + th / 2, f_tag),
        etiqueta,
        f_tag,
        AZUL_PROFUNDO,
        anchor="ms",
    )
    d.text(
        x + 13 + w_tag + 10,
        d.base(y + h / 2, f_nom),
        nombre,
        f_nom,
        TINTA,
        anchor="ls",
    )
    return w


# ---------------------------------------------------------------------------
# Paso 1: Deja el documento
# ---------------------------------------------------------------------------

CHIPS_1 = (("DOCX", "demanda.docx"), ("TXT", "lista-caso.txt"))
CARPETA = (140, 206, 580, 398)
Y_CASA = 118
Y_LLEGADA = 320
ALTO_CHIP = 42
GAP_CHIPS = 14
Y_VUELO_BAJADA = (130, 148, 172, 202)
Y_VUELO_SUBIDA = (202, 172, 148, 130)


def _pos_chips_1(d: Dib):
    anchos = [_medidas_chip(d, et, nom)[0] for et, nom in CHIPS_1]
    total = sum(anchos) + GAP_CHIPS
    x = 360 - total / 2
    return [x, x + anchos[0] + GAP_CHIPS]


def escena1(st):
    d = Dib()
    cabecera(d, 1, "Deja el documento")

    xs = _pos_chips_1(d)
    n = st["n"]
    pulso = st["pulso"]
    resalte = st["resalte"]
    aire = st["aire"]

    # Chips en el aire: se dibujan antes de la carpeta para que esta los tape.
    for i, (et, nom) in enumerate(CHIPS_1):
        if aire[i] is not None:
            chip_archivo(d, xs[i], aire[i], et, nom, ALTO_CHIP)

    # Tarjeta-carpeta
    activa = n > 0
    if activa:
        relleno = NIEBLA if pulso else HIELO
        d.rrect(CARPETA, r=6, fill=relleno, outline=AZUL, width=1.8)
    else:
        d.rrect(CARPETA, r=6, fill=BLANCO)
        dashed_rrect(d, CARPETA, 6, PLATA, 1.6, dash=8, gap=6)

    f_nom = F("mono", 15, 650)
    f_cont = F("sans", 13, 600)
    f_pista = F("sans", 13.5, 420)
    x_izq, x_der = 162, 558
    d.text(x_izq, d.base(234, f_nom), "1-DEJA-AQUI", f_nom, TINTA, anchor="ls")
    contador = {0: "0 archivos", 1: "1 archivo", 2: "2 archivos"}[n]
    d.text(x_der, d.base(234, f_cont), contador, f_cont, AZUL, anchor="rs")
    d.text(
        x_izq,
        d.base(260, f_pista),
        "Suelta aquí los originales del caso",
        f_pista,
        GRIS,
        anchor="ls",
    )
    d.line((x_izq, 284), (x_der, 284), BORDE, 1.0)

    for i, (et, nom) in enumerate(CHIPS_1):
        if i < n:
            chip_archivo(d, xs[i], Y_LLEGADA, et, nom, ALTO_CHIP, resaltado=(resalte == i))
    return d.final()


def fotogramas_1():
    fotos = []

    def add(ms, **kw):
        est = {"n": 0, "pulso": False, "resalte": None, "aire": (Y_CASA, Y_CASA)}
        est.update(kw)
        fotos.append((est, ms))

    add(480)
    for y in Y_VUELO_BAJADA:
        add(CUADRO_MS, aire=(y, Y_CASA))
    add(160, n=1, pulso=True, resalte=0, aire=(None, Y_CASA))
    add(640, n=1, aire=(None, Y_CASA))
    for y in Y_VUELO_BAJADA:
        add(CUADRO_MS, n=1, aire=(None, y))
    add(160, n=2, pulso=True, resalte=1, aire=(None, None))
    add(2880, n=2, aire=(None, None))
    for y in Y_VUELO_SUBIDA:
        add(CUADRO_MS, aire=(y, y))
    add(480)
    return fotos


def _poster_1(e):
    return e["n"] == 2 and not e["pulso"] and e["aire"] == (None, None) and e["resalte"] is None


def _claves_1(fotos):
    predicados = (
        lambda e: True,
        lambda e: e["n"] == 1 and e["pulso"] and e["aire"] == (None, Y_CASA),
        _poster_1,
        lambda e: e["aire"] == (130, Y_CASA),
    )
    return _elegir_indices(fotos, predicados)


# ---------------------------------------------------------------------------
# Paso 2: APONYM seudonimiza
# ---------------------------------------------------------------------------

CHIP_DEMANDA = ("DOCX", "demanda.docx")
FILAS_2 = (
    ("María Soledad Fuentes Riquelme", "[NOMBRE-1-A7F3]"),
    ("12.345.678-9", "[RUT-1-2B9C]"),
)
SALIDAS_2 = (
    ("Copia limpia", "2-SEUDONIMIZADO/demanda.docx"),
    ("Llave local", "llaves/LLAVE-A7F3.pdf"),
    ("Constancia", "manifiesto.json"),
)
YS_SALIDAS_2 = (302, 346, 390)
DX_SALIDA = {1: 22, 2: 8, 3: 0}


def _carril_motor(d: Dib, x0, y0, x1, y1, barrido):
    r = 5
    if barrido is None:
        d.rrect((x0, y0, x1, y1), r=r, fill=TINTA)
    else:
        i = barrido
        cx = (x0 - 40) + i * ((x1 - x0) + 80) / 7.0

        def pintar(capa):
            ld = ImageDraw.Draw(capa)
            w, h = capa.size
            for ancho_banda, color in ((104, TINTA_SUAVE), (40, AZUL)):
                cxp = (cx - x0) * ESCALA
                xa = max(0, int(round(cxp - ancho_banda * ESCALA / 2)))
                xb = min(w, int(round(cxp + ancho_banda * ESCALA / 2)))
                if xb > xa:
                    ld.rectangle((xa, 0, xb - 1, h - 1), fill=color)

        d.capa_rrect((x0, y0, x1, y1), r, TINTA, pintar)

    ft = F("sans", 14, 520)
    d.text(
        (x0 + x1) / 2,
        d.base((y0 + y1) / 2, ft),
        "APONYM · local, sin red",
        ft,
        BLANCO,
        anchor="ms",
    )


def _fila_transformacion(d: Dib, yc, original, marcador, estado):
    f_orig = F("serif", 21, 470, opsz=28)
    f_flecha = F("mono", 14, 600)
    f_marca = F("mono", 14.5, 650)
    h = 42.0
    w_orig = d.largo(original, f_orig) + 30
    w_marca = d.largo(marcador, f_marca) + 26
    w_flecha = d.largo("->", f_flecha)
    gap = 14.0
    total = w_orig + gap + w_flecha + gap + w_marca
    x = 360 - total / 2

    d.rrect((x, yc - h / 2, x + w_orig, yc + h / 2), r=5, fill=BEIGE)
    d.text(x + 15, d.base(yc, f_orig), original, f_orig, TINTA, anchor="ls")
    x += w_orig + gap
    d.text(x, d.base(yc, f_flecha), "->", f_flecha, GRIS, anchor="ls")
    x += w_flecha + gap

    caja = (x, yc - h / 2, x + w_marca, yc + h / 2)
    if estado == 0:
        d.rrect(caja, r=5, fill=HIELO, outline=BORDE_SUAVE, width=1.2)
        cx = x + w_marca / 2
        d.rrect((cx - 23, yc - 3.5, cx + 23, yc + 3.5), r=3.5, fill=BORDE)
    elif estado == 1:
        d.rrect(caja, r=5, fill=HIELO, outline=AZUL, width=1.6)
        d.text(
            x + w_marca / 2,
            d.base(yc, f_marca),
            marcador,
            f_marca,
            AZUL_PROFUNDO,
            anchor="ms",
        )
    else:
        d.rrect(caja, r=5, fill=NIEBLA)
        d.text(
            x + w_marca / 2,
            d.base(yc, f_marca),
            marcador,
            f_marca,
            AZUL_PROFUNDO,
            anchor="ms",
        )


def _fila_salida(d: Dib, x0, y0, etiqueta, ruta):
    x1, y1 = x0 + 632, y0 + 36

    def pintar(capa):
        ImageDraw.Draw(capa).rectangle(
            (0, 0, round(4.5 * ESCALA) - 1, capa.size[1] - 1), fill=AZUL
        )

    d.capa_rrect((x0, y0, x1, y1), 5, BLANCO, pintar, outline=BORDE, width=1.2)

    f_et = F("sans", 13.5, 600)
    d.text(x0 + 20, d.base(y0 + 18, f_et), etiqueta, f_et, TINTA, anchor="ls")

    f_cod = F("mono", 12.5, 550)
    w_cod = d.largo(ruta, f_cod) + 20
    cx1 = x1 - 10
    cx0 = cx1 - w_cod
    d.rrect((cx0, y0 + 6, cx1, y1 - 6), r=3, fill=HIELO)
    d.text((cx0 + cx1) / 2, d.base(y0 + 18, f_cod), ruta, f_cod, AZUL_PROFUNDO, anchor="ms")


def escena2(st):
    d = Dib()
    cabecera(d, 2, "APONYM seudonimiza")

    y_fila = 104
    w_chip = chip_archivo(d, 44, y_fila, CHIP_DEMANDA[0], CHIP_DEMANDA[1], 42)
    bx0 = 44 + w_chip + 12
    _carril_motor(d, bx0, y_fila, 676, y_fila + 42, st["barrido"])

    d.rrect((44, 160, 676, 288), r=6, fill=BLANCO, outline=BORDE, width=1.2)
    _fila_transformacion(d, 195, FILAS_2[0][0], FILAS_2[0][1], st["ma"])
    _fila_transformacion(d, 253, FILAS_2[1][0], FILAS_2[1][1], st["mb"])

    for k, (etq, ruta) in enumerate(SALIDAS_2):
        estado = st["salidas"][k]
        if estado:
            _fila_salida(d, 44 + DX_SALIDA[estado], YS_SALIDAS_2[k], etq, ruta)
    return d.final()


def fotogramas_2():
    fotos = []

    def add(ms, **kw):
        est = {"barrido": None, "ma": 0, "mb": 0, "salidas": (0, 0, 0)}
        est.update(kw)
        fotos.append((est, ms))

    add(480)
    for i in range(8):
        add(CUADRO_MS, barrido=i)
    add(CUADRO_MS, ma=1)
    add(CUADRO_MS, ma=2)
    add(160, ma=2)
    add(CUADRO_MS, ma=2, mb=1)
    add(CUADRO_MS, ma=2, mb=2)
    add(160, ma=2, mb=2)

    sal = [0, 0, 0]
    for r in range(3):
        for v in (1, 2, 3):
            sal[r] = v
            add(CUADRO_MS, ma=2, mb=2, salidas=tuple(sal))
        add(CUADRO_MS, ma=2, mb=2, salidas=tuple(sal))

    add(2800, ma=2, mb=2, salidas=(3, 3, 3))
    add(480)
    return fotos


def _poster_2(e):
    return e["ma"] == 2 and e["mb"] == 2 and e["salidas"] == (3, 3, 3)


def _claves_2(fotos):
    predicados = (
        lambda e: True,
        lambda e: e["barrido"] == 3,
        lambda e: e["ma"] == 2 and e["mb"] == 2 and e["salidas"] == (3, 0, 0),
        _poster_2,
    )
    return _elegir_indices(fotos, predicados)


# ---------------------------------------------------------------------------
# Paso 3: Trabaja con la IA y restaura a mano
# ---------------------------------------------------------------------------

def _pintar_regla(dest, x, yc, marcador, destino):
    """Dibuja la regla de reemplazo [marcador] -> valor a partir de x."""
    f_cod = F("mono", 13, 600)
    w_cod = dest.largo(marcador, f_cod) + 18
    dest.rrect((x, yc - 13, x + w_cod, yc + 13), r=3, fill=NIEBLA)
    dest.text(x + w_cod / 2, dest.base(yc, f_cod), marcador, f_cod, AZUL_PROFUNDO, anchor="ms")
    x += w_cod + 9
    f_fl = F("mono", 13, 500)
    dest.text(x, dest.base(yc, f_fl), "->", f_fl, GRIS, anchor="ls")
    x += dest.largo("->", f_fl) + 9
    f_dest = F("sans", 13.5, 600)
    dest.text(x, dest.base(yc, f_dest), destino, f_dest, TINTA, anchor="ls")


def _barra_reemplazo(d: Dib, st):
    d.rrect((44, 104, 676, 152), r=6, fill=BLANCO, outline=BORDE, width=1.2)
    yc = 128
    teclas = st["teclas"]  # 0: ninguna, 1: Ctrl, 2: Ctrl + H
    f_k = F("sans", 12.5, 600)
    f_mas = F("sans", 13, 500)
    x = 60.0
    for etiqueta in ("Ctrl", "H"):
        if etiqueta == "H":
            d.text(x + 7, d.base(yc, f_mas), "+", f_mas, GRIS, anchor="ls")
            x += 7 + d.largo("+", f_mas) + 7
        pulsada = teclas >= (1 if etiqueta == "Ctrl" else 2)
        w = d.largo(etiqueta, f_k) + 18
        d.rrect(
            (x, yc - 13, x + w, yc + 13),
            r=4,
            fill=TINTA if pulsada else HIELO,
            outline=TINTA if pulsada else BORDE,
            width=1.1,
        )
        d.text(
            x + w / 2,
            d.base(yc, f_k),
            etiqueta,
            f_k,
            BLANCO if pulsada else TINTA,
            anchor="ms",
        )
        x += w

    sep = x + 15
    d.line((sep, yc - 12), (sep, yc + 12), BORDE_SUAVE, 1.0)

    if st["regla"] == 0:
        marcador, destino = "[NOMBRE-1-A7F3]", "María Soledad Fuentes Riquelme"
    else:
        marcador, destino = "[RUT-1-2B9C]", "12.345.678-9"

    x_regla = sep + 16
    dx = st.get("regla_dx", 0.0)
    if dx == 0:
        _pintar_regla(d, x_regla, yc, marcador, destino)
    else:
        # Deslizamiento de la regla recortado al interior de la barra.
        capa = Dib(fondo=BLANCO, caja=(x_regla, 107, 660 - x_regla, 42))
        _pintar_regla(capa, x_regla + dx, yc, marcador, destino)
        capa.imprimir_en(d, x_regla, 107)


def _pintar_token(dest, x, yc, estado, marcador, valor, pulso):
    """Token en linea del editor: 0 normal, 1 contorno, 2 seleccionado, 3 restaurado."""
    if estado == 3:
        f = F("serif", 22, 500, opsz=28)
        w = dest.largo(valor, f) + 14
        dest.rrect(
            (x, yc - 16, x + w, yc + 16),
            r=4,
            fill=BEIGE,
            outline=AZUL if pulso else None,
            width=1.4,
        )
        dest.text(x + 7, dest.base(yc, f), valor, f, TINTA, anchor="ls")
        return w

    f = F("mono", 14.5, 650)
    w = dest.largo(marcador, f) + 16
    if estado == 0:
        dest.rrect((x, yc - 14, x + w, yc + 14), r=4, fill=NIEBLA)
        color = AZUL_PROFUNDO
    elif estado == 1:
        dest.rrect((x, yc - 14, x + w, yc + 14), r=4, fill=NIEBLA, outline=AZUL, width=1.4)
        color = AZUL_PROFUNDO
    else:
        dest.rrect((x, yc - 14, x + w, yc + 14), r=4, fill=BEIGE, outline=AZUL, width=1.4)
        color = TINTA
    dest.text(x + w / 2, dest.base(yc, f), marcador, f, color, anchor="ms")
    return w


def _token_editor(d: Dib, x, yc, estado, marcador, valor, recorte=None, pulso=False):
    """Coloca el token y devuelve su borde derecho; recorte acorta su ancho visible."""
    if estado == 3:
        f = F("serif", 22, 500, opsz=28)
        w_natural = d.largo(valor, f) + 14
    else:
        f = F("mono", 14.5, 650)
        w_natural = d.largo(marcador, f) + 16
    if recorte is None:
        _pintar_token(d, x, yc, estado, marcador, valor, pulso)
        return x + w_natural
    w = max(4.0, min(recorte, w_natural))
    capa = Dib(fondo=BLANCO, caja=(x, yc - 18, w, 36))
    _pintar_token(capa, x, yc, estado, marcador, valor, pulso)
    capa.imprimir_en(d, x, yc - 18)
    return x + w


def _tarjeta_editor(d: Dib, st):
    d.rrect((44, 168, 676, 342), r=6, fill=BLANCO, outline=BORDE, width=1.2)
    yc1, yc2 = 233, 277
    f_serif = F("serif", 22, 450, opsz=28)
    yb1 = d.base(yc1, f_serif)
    yb2 = d.base(yc2, f_serif)

    x = 76.0
    txt = "Comparece doña "
    d.text(x, yb1, txt, f_serif, TINTA, anchor="ls")
    x += d.largo(txt, f_serif)
    x = _token_editor(
        d,
        x,
        yc1,
        st["nombre"],
        "[NOMBRE-1-A7F3]",
        "María Soledad Fuentes Riquelme",
        recorte=st["nombre_w"],
        pulso=st["nombre_pulso"],
    )
    d.text(x, yb1, ",", f_serif, TINTA, anchor="ls")

    x = 76.0
    txt = "RUT "
    d.text(x, yb2, txt, f_serif, TINTA, anchor="ls")
    x += d.largo(txt, f_serif)
    x = _token_editor(
        d,
        x,
        yc2,
        st["rut"],
        "[RUT-1-2B9C]",
        "12.345.678-9",
        recorte=st["rut_w"],
        pulso=st["rut_pulso"],
    )
    d.text(x, yb2, ".", f_serif, TINTA, anchor="ls")


def _pie_llave(d: Dib):
    d.rrect((44, 360, 676, 402), r=5, fill=NIEBLA)
    yc = 381
    f_arch = F("mono", 12.5, 650)
    f_txt = F("sans", 13, 500)
    t1 = "LLAVE-A7F3.pdf"
    t2 = " · Restauración manual fuera del programa"
    w1, w2 = d.largo(t1, f_arch), d.largo(t2, f_txt)
    x = 360 - (w1 + w2) / 2
    d.text(x, d.base(yc, f_arch), t1, f_arch, AZUL_PROFUNDO, anchor="ls")
    d.text(x + w1, d.base(yc, f_txt), t2, f_txt, TINTA_SUAVE, anchor="ls")


def escena3(st):
    d = Dib()
    cabecera(d, 3, "Trabaja con la IA y restaura a mano")
    _barra_reemplazo(d, st)
    _tarjeta_editor(d, st)
    _pie_llave(d)
    return d.final()


def _anchos_token_3():
    d = Dib()
    f_m = F("mono", 14.5, 650)
    f_v = F("serif", 22, 500, opsz=28)
    return {
        "m_nombre": d.largo("[NOMBRE-1-A7F3]", f_m) + 16,
        "v_nombre": d.largo("María Soledad Fuentes Riquelme", f_v) + 14,
        "m_rut": d.largo("[RUT-1-2B9C]", f_m) + 16,
        "v_rut": d.largo("12.345.678-9", f_v) + 14,
    }


def fotogramas_3():
    fotos = []
    anc = _anchos_token_3()

    def add(ms, **kw):
        est = {
            "regla": 0,
            "regla_dx": 0.0,
            "teclas": 0,  # 0: ninguna, 1: Ctrl, 2: Ctrl + H
            "nombre": 0,  # 0 normal, 1 contorno, 2 seleccionado, 3 restaurado
            "nombre_w": None,
            "nombre_pulso": False,
            "rut": 0,
            "rut_w": None,
            "rut_pulso": False,
        }
        est.update(kw)
        fotos.append((est, ms))

    add(560)

    # Transicion 1: Ctrl + H sobre el nombre, seleccion, reemplazo y cambio de regla.
    add(CUADRO_MS, teclas=1)
    add(CUADRO_MS, teclas=2, nombre=1)
    add(CUADRO_MS, teclas=2, nombre=2)
    add(CUADRO_MS, nombre=2, nombre_w=anc["m_nombre"] * 0.68, regla_dx=-55.0)
    add(CUADRO_MS, nombre=2, nombre_w=anc["m_nombre"] * 0.34, regla_dx=-110.0)
    add(CUADRO_MS, nombre=3, nombre_w=anc["v_nombre"] * 0.34, nombre_pulso=True, regla=1, regla_dx=96.0)
    add(CUADRO_MS, nombre=3, nombre_w=anc["v_nombre"] * 0.68, regla=1, regla_dx=30.0)
    add(CUADRO_MS, nombre=3, regla=1)
    add(240, nombre=3, regla=1)

    # Transicion 2: Ctrl + H sobre el RUT y reemplazo.
    add(CUADRO_MS, teclas=1, nombre=3, regla=1)
    add(CUADRO_MS, teclas=2, nombre=3, regla=1, rut=1)
    add(CUADRO_MS, teclas=2, nombre=3, regla=1, rut=2)
    add(CUADRO_MS, nombre=3, regla=1, rut=2, rut_w=anc["m_rut"] * 0.68)
    add(CUADRO_MS, nombre=3, regla=1, rut=2, rut_w=anc["m_rut"] * 0.34)
    add(CUADRO_MS, nombre=3, regla=1, rut=3, rut_w=anc["v_rut"] * 0.34, rut_pulso=True)
    add(CUADRO_MS, nombre=3, regla=1, rut=3, rut_w=anc["v_rut"] * 0.68)
    add(CUADRO_MS, nombre=3, regla=1, rut=3)

    add(3440, nombre=3, regla=1, rut=3)
    add(480)
    return fotos


def _poster_3(e):
    return (
        e["nombre"] == 3
        and e["rut"] == 3
        and e["regla"] == 1
        and e["teclas"] == 0
        and e["nombre_w"] is None
        and e["rut_w"] is None
        and not e["nombre_pulso"]
        and not e["rut_pulso"]
    )


def _claves_3(fotos):
    predicados = (
        lambda e: True,
        lambda e: e["teclas"] == 2 and e["nombre"] == 2 and e["nombre_w"] is None,
        lambda e: e["teclas"] == 2 and e["rut"] == 2 and e["rut_w"] is None,
        _poster_3,
    )
    return _elegir_indices(fotos, predicados)


# ---------------------------------------------------------------------------
# Paleta, empaquetado y verificacion
# ---------------------------------------------------------------------------

def _elegir_indices(fotos, predicados):
    indices = []
    for pred in predicados:
        for i, (est, _) in enumerate(fotos):
            if pred(est):
                indices.append(i)
                break
    return indices


def _fusionar(cuadros):
    fusionados = []
    for im, ms in cuadros:
        datos = im.tobytes()
        if fusionados and fusionados[-1][2] == datos:
            fusionados[-1][1] += ms
        else:
            fusionados.append([im, ms, datos])
    return [(im, ms) for im, ms, _ in fusionados]


def _kb(n_bytes):
    return n_bytes / 1024.0


def _leer_gif(ruta):
    with Image.open(ruta) as gif:
        n = gif.n_frames
        total = 0
        for i in range(n):
            gif.seek(i)
            total += int(gif.info.get("duration", 0))
        return gif.size, n, total, gif.info.get("loop")


def _verificar_cuadros(ruta, esperados):
    """Reabre el GIF y confirma que cada cuadro compuesto coincide con el disenado."""
    with Image.open(ruta) as gif:
        if gif.n_frames != len(esperados):
            raise SystemExit(
                f"{ruta.name}: {gif.n_frames} cuadros releidos != {len(esperados)} disenados"
            )
        for i, esperado in enumerate(esperados):
            gif.seek(i)
            if gif.convert("RGB").tobytes() != esperado.tobytes():
                raise SystemExit(f"{ruta.name}: el cuadro {i} no coincide al releer el GIF")


def generar():
    especificaciones = (
        {
            "clave": "paso-1-deja",
            "fotogramas": fotogramas_1,
            "render": escena1,
            "poster": _poster_1,
            "claves": _claves_1,
        },
        {
            "clave": "paso-2-seudonimiza",
            "fotogramas": fotogramas_2,
            "render": escena2,
            "poster": _poster_2,
            "claves": _claves_2,
        },
        {
            "clave": "paso-3-restaura",
            "fotogramas": fotogramas_3,
            "render": escena3,
            "poster": _poster_3,
            "claves": _claves_3,
        },
    )

    if not DIR_FUENTES.is_dir():
        raise SystemExit(f"No se encontro la carpeta de fuentes: {DIR_FUENTES}")
    DIR_SALIDA.mkdir(parents=True, exist_ok=True)

    # 1) Dibujar todos los cuadros a 2x y reducirlos a 720x450.
    escenas = []
    for esp in especificaciones:
        fotos = esp["fotogramas"]()
        cuadros = [esp["render"](est) for est, _ in fotos]
        escenas.append({"esp": esp, "fotos": fotos, "cuadros": cuadros})

    # 2) Aprender la paleta fija desde una hoja de contactos de frames clave.
    claves = []
    for esc in escenas:
        for idx in esc["esp"]["claves"](esc["fotos"]):
            claves.append(esc["cuadros"][idx])
    columnas = 4
    filas = int(math.ceil(len(claves) / columnas))
    hoja = Image.new("RGB", (W * columnas, H * filas), FONDO)
    for k, im in enumerate(claves):
        hoja.paste(im, ((k % columnas) * W, (k // columnas) * H))
    pal_ref = hoja.quantize(
        colors=COLORES_PALETA, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )

    # 3) Cuantizar, fusionar cuadros identicos consecutivos y guardar.
    lineas = []
    total_gifs = 0
    total_pngs = 0
    detalle = []

    for esc in escenas:
        clave = esc["esp"]["clave"]
        fotos = esc["fotos"]
        cuadros_p = [
            (im.quantize(palette=pal_ref, dither=Image.Dither.NONE), ms)
            for im, (_, ms) in zip(esc["cuadros"], fotos)
        ]
        fusionados = _fusionar(cuadros_p)
        cuadros_gif = [im for im, _ in fusionados]
        duraciones = [ms for _, ms in fusionados]

        ruta_gif = DIR_SALIDA / f"{clave}.gif"
        cuadros_gif[0].save(
            ruta_gif,
            format="GIF",
            save_all=True,
            append_images=cuadros_gif[1:],
            duration=duraciones,
            loop=0,
            optimize=True,
            disposal=1,
        )

        indice_poster = next(i for i, (est, _) in enumerate(fotos) if esc["esp"]["poster"](est))
        poster = esc["cuadros"][indice_poster].quantize(
            palette=pal_ref, dither=Image.Dither.NONE
        )
        ruta_png = DIR_SALIDA / f"{clave}.png"
        poster.save(ruta_png, format="PNG", optimize=True)

        tam_gif, n_gif, dur_gif, loop = _leer_gif(ruta_gif)
        _verificar_cuadros(ruta_gif, [im.convert("RGB") for im in cuadros_gif])
        peso_gif = ruta_gif.stat().st_size
        peso_png = ruta_png.stat().st_size
        with Image.open(ruta_png) as png:
            tam_png = png.size
        total_gifs += peso_gif
        total_pngs += peso_png

        lineas.append(
            f"{ruta_gif.relative_to(RAIZ).as_posix():40s} {tam_gif[0]}x{tam_gif[1]}  "
            f"{n_gif:2d} frames  {dur_gif:5d} ms  {_kb(peso_gif):7.1f} KB"
        )
        lineas.append(
            f"{ruta_png.relative_to(RAIZ).as_posix():40s} {tam_png[0]}x{tam_png[1]}  "
            f"poster P    sin animacion  {_kb(peso_png):7.1f} KB"
        )
        detalle.append((clave, tam_gif, n_gif, dur_gif, loop, peso_gif, peso_png, tam_png))

        if tam_gif != (W, H):
            raise SystemExit(f"{ruta_gif.name}: tamano inesperado {tam_gif}")
        if loop != 0:
            raise SystemExit(f"{ruta_gif.name}: loop={loop}, se esperaba 0")
        if not (DURACION_MIN_MS <= dur_gif <= DURACION_MAX_MS):
            raise SystemExit(
                f"{ruta_gif.name}: duracion {dur_gif} ms fuera de "
                f"[{DURACION_MIN_MS}, {DURACION_MAX_MS}]"
            )
        if dur_gif != sum(duraciones):
            raise SystemExit(
                f"{ruta_gif.name}: duracion releida {dur_gif} != disenada {sum(duraciones)}"
            )
        if peso_gif > TOPE_GIF_KB * 1024:
            raise SystemExit(
                f"{ruta_gif.name}: {_kb(peso_gif):.1f} KB supera el tope de {TOPE_GIF_KB} KB"
            )
        if peso_png > TOPE_PNG_KB * 1024:
            raise SystemExit(
                f"{ruta_png.name}: {_kb(peso_png):.1f} KB supera el tope de {TOPE_PNG_KB} KB"
            )

    total_todo = total_gifs + total_pngs
    if total_gifs > TOPE_TOTAL_GIF_KB * 1024:
        raise SystemExit(
            f"GIF totales: {_kb(total_gifs):.1f} KB superan el tope de {TOPE_TOTAL_GIF_KB} KB"
        )

    print("APONYM - recursos de pasos generados")
    for linea in lineas:
        print("  " + linea)
    print(
        f"Total GIF: {_kb(total_gifs):.1f} KB ({total_gifs / (1024 * 1024):.2f} MB) en "
        f"{len(detalle)} archivos | Total general ({2 * len(detalle)} archivos): "
        f"{_kb(total_todo):.1f} KB ({total_todo / (1024 * 1024):.2f} MB)"
    )
    for clave, _, n_gif, dur_gif, _, peso_gif, peso_png, _ in detalle:
        if peso_gif > IDEAL_GIF_KB * 1024:
            print(f"Aviso: {clave}.gif pesa {_kb(peso_gif):.1f} KB (ideal <= {IDEAL_GIF_KB} KB)")
        if peso_png > IDEAL_PNG_KB * 1024:
            print(f"Aviso: {clave}.png pesa {_kb(peso_png):.1f} KB (ideal <= {IDEAL_PNG_KB} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(generar())
