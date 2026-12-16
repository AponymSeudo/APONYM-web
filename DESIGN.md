# Diseño del sitio APONYM

Reglas de diseño y verificación de `aponym-web`. Resume solo lo que aplica a este
sitio estático; los créditos y las licencias están al final.

## Reglas que no se negocian

- HTML y CSS sin JavaScript, sin dependencias ni recursos externos. Gate:
  `python herramientas\verificar_sitio.py`.
- Tipografía recta: comillas `"` y `'`, guion `-`; nada de comillas curvas o
  angulares, guion largo ni puntos suspensivos tipográficos.
- Privacidad: sin analytics, cookies, formularios ni terceros. Contacto por
  `mailto:` y WhatsApp.
- Móvil y tablet (<= 900 px): documento vertical con el orden actual. Escritorio
  (>= 901 px): carril horizontal de 9 viñetas.
- No commitear sin indicación explícita de Damián.

## Carril de escritorio

- `main.carril`: `display:flex`, `overflow-x:auto`, `scroll-snap-type:x mandatory`,
  `scroll-behavior:smooth`. Cada `section.vineta` ocupa el 100 % y usa
  `scroll-snap-align:start` y `scroll-snap-stop:always`.
- Cada viñeta lleva `div.vineta__panel` (vidrio) y `div.vineta__controles` con
  anclas anterior/siguiente. Ids estables en orden: `portada`, `problema`,
  `cumplimiento`, `como-funciona`, `la-llave`, `reemplaza`, `comparacion`,
  `local`, `equipo-contacto`. El nav apunta a `#cumplimiento`, `#como-funciona`,
  `#reemplaza`, `#local` y `#contacto` (este último dentro de la viñeta 9).
- La rueda vertical del mouse no mueve un carril horizontal en Chrome. La
  navegación en PC es el nav y las flechas anterior/siguiente; no agregar
  JavaScript para forzarla.
- Teclado: `main` lleva `tabindex="0"`; con el foco en el carril, las flechas
  mueven una viñeta. El primer tabulador cae en el skip link `.saltar`.
- `prefers-reduced-motion: reduce`: `scroll-behavior: auto`; el snap se conserva
  porque es navegación, no adorno.
- Pantallas bajas (<= 800 px de alto): versión compacta en
  `@media (min-width: 901px) and (max-height: 800px)`. Cada viñeta admite
  `overflow-y:auto` como respaldo; a 1440x900, 1536x864 y 1366x768 ninguna lo usa.
  A 1024x768, 1280x720 y 901x800 alguna viñeta sí lo usa (hasta ~42 px en
  `local` a 901x800); es el respaldo previsto y no corta contenido.
- `main` conserva `tabindex="0"` en móvil aunque no haya carril: es una parada
  extra de tabulación, aceptada para no necesitar JavaScript.
- Los botones `.boton` quedan fuera de la regla que aplana el vidrio
  (`.vidrio:not(.contacto):not(.boton)`): así el botón fantasma del hero y el de
  WhatsApp del cierre conservan su fondo, su hover y su contraste.
- En móvil, las viñetas 4 y 5 (`como-funciona` y `la-llave`) son una sola
  sección partida y conservan el ritmo vertical original (56 px arriba, 56 px
  abajo; regla en `@media (max-width: 900px)`).

## Vidrio

- Material, no adorno: fondo translúcido, borde de 1 px, luz superior de 1 px y
  sombra con offset. Tres niveles como máximo: panel, tarjeta plana y fondo.
- Dentro de una viñeta no se anida vidrio con blur: los `.vidrio` internos pasan
  a fondo plano (regla `.vineta__panel .vidrio:not(.contacto)`).
- "Local por diseño" y "Para quién es" comparten panel oscuro (`vineta--oscura`);
  el texto claro se hereda y las tarjetas de "Para quién" llevan su propio color.
- Contraste medido sobre el compuesto: texto normal >= 4.5:1. No usar `--muted`
  sobre `--beige` (4,28) ni sobre `--plata` (3,72).

## Movimiento y estados

- Curvas: interacción 120-180 ms con `cubic-bezier(0.23, 1, 0.32, 1)`;
  desplazamiento de pantalla completa 500-700 ms con
  `cubic-bezier(0.77, 0, 0.175, 1)` si se implementa con `transform`.
- Solo `transform` y `opacity`; nada de `transition: all`.
- `:active` en botones y controles: `scale(0.97)` y `scale(0.94)`.
- Hover solo bajo `(hover: hover) and (pointer: fine)`.
- `prefers-reduced-motion`: sin desplazamientos; se conserva la opacidad que
  informa.
- Foco visible con `:focus-visible` y offset; el skip link aparece a 12 px del
  borde al recibir foco.

## Accesibilidad y QA

- Un solo `h1`; encabezados sin saltos de nivel (hoy: 29 encabezados, 0 saltos).
- `alt` en todas las imágenes; decorativas con `alt=""`.
- Blancos táctiles >= 44 px en <= 900 px (marca, nav, CTA y pie).
- Cada imagen con `width` y `height`; `panel.png` (1000x316) en escritorio y
  `panel-mobile.png` (900x574) en <= 640 px.
- Sin contadores de sección (01/06), sin flechas de "scroll", sin frases de
  relleno.
- No cambiar copy legal ni claims sin revisión de Damián.

## Verificación

1. Gate: `python herramientas\verificar_sitio.py`.
2. Runbook Playwright CLI (global, fuera del repo):
   - Servir el repo: `python -m http.server 8765 --bind 127.0.0.1`
   - `playwright-cli open http://127.0.0.1:8765/ --browser=chrome`
   - `playwright-cli resize 1440 900`
   - `playwright-cli click "header nav a[href='#reemplaza']"` y luego
     `playwright-cli --raw eval "document.querySelector('main').scrollLeft"`
     debe dar `7200` (cinco anchos de 1440: es la sexta viñeta, índice 5).
   - `playwright-cli screenshot --filename=slide.png`; `playwright-cli resize 390 844`
     para móvil.
   - `playwright-cli set-reduced-motion reduce` y
     `playwright-cli --raw eval "getComputedStyle(document.querySelector('main')).scrollBehavior"`
     debe dar `"auto"`.
   - `playwright-cli snapshot` para el orden de tabulación;
     `playwright-cli close` al terminar.
   - Playwright CLI bloquea `file:`; usar el servidor HTTP local.

## Qué no hacer

- Agregar JavaScript, fuentes externas, frameworks, iconos por CDN o imágenes de
  stock.
- Scroll-driven con motor JS (scroll-craft), scroll horizontal forzado por rueda
  o shaders.
- Anidar vidrio con vidrio o repetir el mismo panel sin contraste entre secciones.
- Tocar el orden o los estilos de móvil desde reglas de escritorio.

## Créditos

- `emilkowalski/skills` (`emil-design-eng`), MIT: curvas, duraciones, `:active`,
  hover y reduced-motion.
- `Leonxlnx/taste-skill`, MIT: checklist de QA (blancos táctiles, skip link,
  encabezados, contraste, peso).
- `nateherkai/scroll-craft` (`references/taste.md`, `devices.md`), MIT:
  profundidad del vidrio, medición del overflow y reduced-motion en carriles.
- `microsoft/playwright-cli`, Apache-2.0: verificación en navegador.
