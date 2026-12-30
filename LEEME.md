# aponym-web - sitio público de APONYM

Sitio estático con galería horizontal full-bleed en escritorio (`>= 901 px`)
impulsada por GSAP + ScrollTrigger locales y la paleta oficial "Azul de archivo".
En móvil y tablet (`<= 900 px`) se despliega en bandas verticales. Sin framework,
sin build y sin recursos externos.

## Verificar

```
python herramientas\verificar_sitio.py
```

Comprueba que solo existan los scripts locales permitidos (`vendor/gsap.min.js`,
`vendor/ScrollTrigger.min.js`, `app.js`), sin scripts inline, sin recursos
externos, enlaces/anclas/fuentes locales válidos y tipografía recta.

## Regenerar assets

```
python herramientas\preparar_logo.py "ruta\al\jpeg"
python herramientas\generar_gifs.py
```

`preparar_logo.py` regenera `assets/minilogo.png` y sus dos versiones difuminadas desde el JPEG 2048x2048 de Gemini (por defecto `C:\Users\dpint\Downloads\Gemini_Generated_Image.jpeg`). `generar_gifs.py` regenera los GIF y posters PNG de los tres pasos en `assets/pasos/`. Ambos usan solo Pillow y la biblioteca estándar.

## Regenerar EULA

```
python herramientas\eula_html.py
```
