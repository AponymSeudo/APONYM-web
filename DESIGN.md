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

- `main.carril`: `display:flex`, `gap: clamp(16px, 1.6vw, 28px)`,
  `align-self:center`, `width: min(100vw, 1920px)` y
  `padding-inline: calc((min(100vw, 1920px) - var(--vineta-ancho)) / 2)`,
  `overflow-x:auto`, `scroll-snap-type:x mandatory`, `scroll-behavior:smooth`.
  Cada `section.vineta` mide `--vineta-ancho: min(85vw, 1180px)` y usa
  `scroll-snap-align:center` y `scroll-snap-stop:always`: la viñeta vecina
  asoma a los costados (~107 px a 1440, ~153 px a 1536, ~81 px a 1366 y
  ~342 px a 1920) como continuidad visual. En pantallas más anchas que
  1920 px el carril se queda en 1920 px y se centra, para que los rangos
  de la línea de vista (vecina en reposo <= ~11 %) no cambien.
- Cabecera, pie, contenido interno (`.contenedor:not(.contacto)`), `.contacto` y
  `.vineta__controles` comparten `--panel-pad: clamp(28px, 3.4vw, 48px)` para
  alinearse en un mismo riel vertical.
- Cada viñeta lleva `div.vineta__panel` (vidrio, estirado a la altura del carril
  para que los controles no salten) y `div.vineta__controles` en grilla fija de
  dos casillas (`44px 44px`; `36px 36px` en `<= 800 px` de alto), con anterior
  siempre en columna 1 y siguiente en columna 2. Ids estables en orden:
  `portada`, `problema`, `cumplimiento`, `como-funciona`, `la-llave`,
  `reemplaza`, `comparacion`, `local`, `equipo-contacto`. El nav (pastillas
  discretas + CTA rellena) apunta a `#cumplimiento`, `#como-funciona`,
  `#reemplaza`, `#local` y `#contacto` (este último dentro de la viñeta 9).
- La rueda vertical del mouse no mueve un carril horizontal en Chrome. La
  navegación en PC es el nav y las flechas anterior/siguiente; no agregar
  JavaScript para forzarla.
- Teclado: `main` lleva `tabindex="0"`; con el foco en el carril, las flechas
  mueven una viñeta. El primer tabulador cae en el skip link `.saltar`.
- `prefers-reduced-motion: reduce`: sin timelines ni desplazamientos, contenido
  completo y `scroll-behavior: auto`; el snap se conserva porque es navegación,
  no adorno.
- Pantallas bajas (<= 800 px de alto): versión compacta en
  `@media (min-width: 901px) and (max-height: 800px)`. Cada viñeta admite
  `overflow-y:auto` como respaldo; a 1440x900, 1536x864, 1366x768 y 1920x950
  las 9 viñetas caben sin scroll interno (`scrollHeight - clientHeight = 0`).
  En pantallas más chicas alguna viñeta sí usa el respaldo, sin recortar
  contenido: a 1024x768 `local` (~116 px) y el resto hasta ~29 px; a 1280x720
  `local` (~47 px), `la-llave` (~40 px) y `portada` (~31 px); a 901x800
  `local` (~128 px) y el resto hasta ~20 px.
- `main` conserva `tabindex="0"` en móvil aunque no haya carril: es una parada
  extra de tabulación, aceptada para no necesitar JavaScript.
- Los botones `.boton` quedan fuera de la regla que aplana el vidrio
  (`.vidrio:not(.contacto):not(.boton)`): así el botón fantasma del hero y el de
  WhatsApp del cierre conservan su fondo, su hover y su contraste.
- En móvil, las viñetas 4 y 5 (`como-funciona` y `la-llave`) son una sola
  sección partida y conservan el ritmo vertical original (56 px arriba, 56 px
  abajo; regla en `@media (max-width: 900px)`).

## Vidrio

- Material, no adorno: fondo translúcido (`rgba(255, 255, 255, .60)` con
  `blur(18px) saturate(140%)`), tinte leve de cristal por zona
  (`--tinte-cristal`: marfil en portada/cierre, niebla fría en
  problema/cumplimiento/comparación y papel neutro en el resto), especular
  diagonal tenue en `.vineta__panel::before`, borde de 1 px, luz superior de
  1 px (`inset 0 1px 0 rgba(255, 255, 255, .86)`), segundo borde interior sutil
  y sombra exterior multicapa con offset y tinte (nunca halo). Tres niveles como
  máximo: panel, tarjeta plana y fondo.
- Dentro de una viñeta no se anida vidrio con blur: `.vidrio:not(.contacto):not(.boton)`,
  `.limite`, `.paso__numero`, `.lista li` y `.vidrio--oscuro` pasan a
  `backdrop-filter: none` en escritorio. Los botones `.boton--fantasma` conservan su
  blur propio: no son tarjetas.
- "Local por diseño" y "Para quién es" comparten panel oscuro de vidrio ahumado
  (`vineta--oscura`) con degradado profundo, especular propio y borde interior
  tenue; el texto claro se hereda y las tarjetas de "Para quién" llevan su
  propio color.
- Contraste medido sobre el compuesto real a 1440x900: texto normal >= 5.39:1 en
  vidrio claro, >= 5.70:1 en vidrio oscuro, `.nav__cta` 16.57:1, controles y foco
  >= 6.63:1. No usar `--muted` sobre `--beige` (4,28) ni sobre `--plata` (3,72).

## Movimiento y estados

- Curvas: interacción 120-180 ms con `cubic-bezier(0.23, 1, 0.32, 1)`.
- Scroll-driven animations en CSS puro dentro de
  `@media (min-width: 901px) and (prefers-reduced-motion: no-preference)`:
  - `@supports (animation-timeline: view())`: cada `.vineta` publica
    `view-timeline: --vineta inline` (`animation-timing-function: linear` en el
    timeline y curvas en los keyframes). En `cover` (centrada = 50 %, vecina
    <= 11 % o >= 89 %):
    - `.vineta__panel`: entrada `cover 12% 44%`, salida `cover 56% 88%`
      (`opacity .64 -> 1 -> .64`, `scale .955 -> 1 -> .965`).
    - `.vineta__panel::before` (especular): `cover 22% 50%` y `cover 50% 80%`.
    - `.vineta__controles`: `cover 26% 46%` y `cover 54% 74%` (solo `opacity`
      `.16 -> 1 -> .16`, sin desplazamiento).
    - Contenido en 4 niveles escalonados sin anidar animaciones
      (`cover 13%-41%`, `16%-44%`, `19%-46%`, `22%-48%`; salida `cover 58%-86%`;
      `opacity .22 -> 1`, `translateY(14px) -> none`).
  - `@supports (timeline-scope: none) and (animation-timeline: scroll())`:
    línea de progreso de 2 px bajo `.cabecera` ligada a
    `scroll-timeline: --carril inline` (`scaleX(0.1111 -> 1)`).
  - Sin soporte o con `prefers-reduced-motion: reduce`: no se declaran
    timelines; el contenido cae al estado final visible (`opacity: 1`,
    `transform: none`).
- Solo `transform` y `opacity`; nada de `transition: all` ni animar
  `backdrop-filter`, `width`, `height`, `top` o `left`.
- `:active` en botones, enlaces de nav y controles: `scale(0.97)` y
  `scale(0.94)`.
- Hover solo bajo `(hover: hover) and (pointer: fine)`.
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
     `playwright-cli --raw eval "Math.round(document.querySelector('main').scrollLeft)"`
     debe dar `6015` (cinco pasos de `1180 + 23 px` de hueco: es la sexta viñeta, índice 5).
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
