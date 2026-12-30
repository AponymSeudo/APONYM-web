#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regenera los PNG del minilogo oficial de APONYM desde el JPEG de Gemini.

Uso:  python herramientas\\preparar_logo.py [ruta_jpeg]

Sin argumento usa Path.home() / "Downloads" / "Gemini_Generated_Image.jpeg".
La raiz del repo se resuelve desde la ubicacion del script (funciona desde
cualquier cwd). Salida 0 si todo va bien; 1 con mensaje claro si falta el JPEG.

Genera de forma determinista (solo Pillow + stdlib, sin aleatoriedad):
  assets/minilogo.png          640x532 RGBA, tinta #13202A, alfa desde luminancia
  assets/minilogo-blur-sm.png  360x307 RGBA, GaussianBlur 5 px, alfa pico 235
  assets/minilogo-blur-md.png  360x311 RGBA, GaussianBlur 10 px, alfa pico 224
"""
import sys
from pathlib import Path

from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
JPEG_POR_DEFECTO = Path.home() / "Downloads" / "Gemini_Generated_Image.jpeg"

TINTA = (19, 32, 42)  # #13202A
PISO_RUIDO = 0.04     # 4% de piso para dejar limpio el ruido JPEG del fondo
LUMBRAL_ALFA = 8      # alfa > 8 define la tinta y su bbox de recorte

MINILOGO = (640, 532)
MINILOGO_CONTENIDO = (624, 516)
MINILOGO_PADDING = 8

# archivo: (lienzo, tamano del contenido, radio blur, alfa pico)
DIFUMINADOS = {
    "minilogo-blur-sm.png": ((360, 307), (300, 248), 5, 235),
    "minilogo-blur-md.png": ((360, 311), (270, 223), 10, 224),
}


def _luminancia_tinta(l_img: Image.Image) -> float:
    """Luminancia mediana de la tinta (pixeles oscuros, L < 100)."""
    histograma = l_img.histogram()
    total = sum(histograma[:100])
    if total == 0:
        raise ValueError("la imagen no tiene pixeles de tinta oscuros")
    acumulado = 0
    for valor in range(100):
        acumulado += histograma[valor]
        if acumulado * 2 >= total:
            return float(valor)
    return 0.0


def alfa_desde_jpeg(ruta: Path) -> tuple[Image.Image, tuple[int, int, int, int]]:
    """Extrae el alfa de tinta a resolucion fuente y devuelve (alfa recortado, bbox)."""
    with Image.open(ruta) as origen:
        l_img = origen.convert("RGB").convert("L")
    tinta_lum = _luminancia_tinta(l_img)

    # Alfa lineal desde luminancia (fondo blanco = 0, tinta = 1), con piso de ruido
    # y reescalado para que el interior de la tinta vuelva a 255.
    lut = []
    for valor in range(256):
        bruto = (255 - valor) / (255.0 - tinta_lum)
        limpio = (bruto - PISO_RUIDO) / (1.0 - PISO_RUIDO)
        lut.append(max(0, min(255, round(limpio * 255))))
    alfa = l_img.point(lut)

    mascara = alfa.point(lambda v: 255 if v > LUMBRAL_ALFA else 0)
    bbox = mascara.getbbox()
    if bbox is None:
        raise ValueError("no se encontro tinta en la imagen")
    return alfa.crop(bbox), bbox


def con_tinta(alfa: Image.Image) -> Image.Image:
    """Arma un RGBA con RGB tinta exacta en todos los pixeles y el alfa dado."""
    canales = [Image.new("L", alfa.size, componente) for componente in TINTA]
    return Image.merge("RGBA", (*canales, alfa))


def construir_minilogo(alfa: Image.Image) -> Image.Image:
    contenido = alfa.resize(MINILOGO_CONTENIDO, Image.Resampling.LANCZOS)
    lienzo = Image.new("L", MINILOGO, 0)
    lienzo.paste(contenido, (MINILOGO_PADDING, MINILOGO_PADDING))
    return con_tinta(lienzo)


def construir_difuminado(alfa: Image.Image, lienzo: tuple[int, int],
                         contenido: tuple[int, int], radio: float,
                         pico: int) -> Image.Image:
    ancho, alto = lienzo
    c_ancho, c_alto = contenido
    reducido = alfa.resize((c_ancho, c_alto), Image.Resampling.LANCZOS)
    base = Image.new("L", lienzo, 0)
    base.paste(reducido, ((ancho - c_ancho) // 2, (alto - c_alto) // 2))
    borroso = base.filter(ImageFilter.GaussianBlur(radio))
    actual = borroso.getextrema()[1]
    if actual == 0:
        raise ValueError("el difuminado quedo vacio")
    if actual != pico:
        # Normaliza el pico al valor pedido (el cero sigue siendo cero).
        borroso = borroso.point(lambda v: round(v * pico / actual))
    return con_tinta(borroso)


def guardar(imagen: Image.Image, ruta: Path) -> int:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    imagen.save(ruta, format="PNG", optimize=True)
    return ruta.stat().st_size


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1:
        print("[ERROR] Uso: python herramientas\\preparar_logo.py [ruta_jpeg]")
        return 1
    ruta_jpeg = Path(args[0]) if args else JPEG_POR_DEFECTO
    if not ruta_jpeg.is_file():
        print(f"[ERROR] No encuentro el JPEG de origen: {ruta_jpeg}")
        print('[ERROR] Pasa la ruta como argumento: python herramientas\\preparar_logo.py "ruta\\al\\jpeg"')
        return 1

    try:
        alfa, bbox = alfa_desde_jpeg(ruta_jpeg)
    except (OSError, ValueError) as exc:
        print(f"[ERROR] No se pudo procesar el JPEG {ruta_jpeg}: {exc}")
        return 1

    b_ancho = bbox[2] - bbox[0]
    b_alto = bbox[3] - bbox[1]
    print(f"[OK] Origen: {ruta_jpeg} (bbox de tinta {bbox}, {b_ancho}x{b_alto})")

    salidas: list[tuple[str, Image.Image]] = []
    salidas.append(("minilogo.png", construir_minilogo(alfa)))
    for nombre, (lienzo, contenido, radio, pico) in DIFUMINADOS.items():
        salidas.append((nombre, construir_difuminado(alfa, lienzo, contenido, radio, pico)))

    for nombre, imagen in salidas:
        destino = ASSETS / nombre
        peso = guardar(imagen, destino)
        ancho, alto = imagen.size
        pico_alfa = imagen.getchannel("A").getextrema()[1]
        print(f"[OK] assets/{nombre}: {ancho}x{alto} {imagen.mode}, {peso} bytes, alfa pico {pico_alfa}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
