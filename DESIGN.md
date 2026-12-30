# Diseño del sitio APONYM

Viñetas cristalizadas horizontales con paleta oficial **"Azul de archivo"**
(`aponym-paleta.html`) y fondo difuminado de profundidad con múltiples
instancias del **minilogo oficial de APONYM** (`assets/minilogo.png`).

## Reglas que no se negocian

- HTML, CSS y tres scripts locales exclusivamente: `vendor/gsap.min.js`,
  `vendor/ScrollTrigger.min.js` y `app.js`. Sin scripts inline, sin manejadores
  `on*`, sin CDNs ni terceros. Gate: `python herramientas\verificar_sitio.py`.
- Tipografía recta: comillas `"` y `'`, guion `-`.
- Privacidad: sin analytics, cookies, formularios, fuentes externas ni terceros.
- Copy legal y de producto fiel. No commitear sin indicación explícita de Damián.

## Minilogo oficial y fondo cristalizado

- `assets/minilogo.png`: minilogo oficial `A+Y` transparente en `#13202A`
  (`640x532`), usado en el sello APY. Para el fondo `.fondo-marca` se usan 10
  capas **pre-difuminadas** offline (`assets/minilogo-blur-sm.png`, `360x307`,
  blur 5 px y alfa pico 235; `assets/minilogo-blur-md.png`, `360x311`, blur
  10 px y alfa pico 224; sin `filter: blur()` CSS en vivo) para evitar
  repintado de mosaicos GPU al deslizar en horizontal.
- Regeneración determinista del minilogo: `python herramientas\preparar_logo.py ["ruta JPEG"]`
  (por defecto `C:\Users\dpint\Downloads\Gemini_Generated_Image.jpeg`; solo
  Pillow + stdlib). Fuente Gemini `2048x2048`; alfa por luminancia con piso de
  ruido JPEG; arte a `624x516` con padding de `8 px`; salida `minilogo.png` y
  los dos difuminados.
- Iconos: `assets/icono.png` (`256`, placa oscura con el monograma en blanco;
  también es el `link rel="icon"`) y `assets/isotipo.png` (`96`, transparente)
  usan el monograma `A+Y` (se generan con `herramientas\preparar-marca.py` del
  repo del producto). El wordmark "Aponym" (`assets/logo-header.png`, `230x64`,
  tinta; `assets/logo-claro.png`, `187x52`, blanco) se mantiene **sin** el
  monograma, con su diseño original. `assets/og.png` (`1200x630`) se regenera
  con `python herramientas\generar_og.py` (Pillow; fuentes locales e
  `icono.png`: placa oscura con el monograma, copy vigente y minilogos
  difuminados tenues).
- Recursos de pasos: `assets/pasos/paso-1-deja`, `paso-2-seudonimiza` y
  `paso-3-restaura` en `.gif` + `.png` (`720x450`; dibujo a 2x reducido con
  LANCZOS, paleta fija única MEDIANCUT sin dither, holds fusionados, bucle de
  `5760`/`6000`/`6000` ms en `18`/`23`/`18` cuadros). Pesos GIF/PNG:
  `74.8`/`9.4`, `67.1`/`18.7` y `63.6`/`16.1` KB (total `205.4` KB). Se
  regeneran con `python herramientas\generar_gifs.py` (solo Pillow + stdlib);
  los `.png` son posters para `prefers-reduced-motion`.
- Rendimiento de cristal: solo las viñetas visibles (`.is-cerca`, máximo 3:
  anterior, actual y siguiente) activan `backdrop-filter: blur(12px) saturate(135%)`;
  la pista se mueve con `force3D: true` y aterriza en `translateX` entero, y el
  cristal activo limpia `transform` al llegar para conservar ClearType nativo.
- Carga y cadencia: rueda pausada a `1.2 s` por gesto (`COOLDOWN = 1200`),
  coherente con el total de la carga por bloques (`~1.0-1.2 s`). El skeleton
  arquitectónico (`.esqueleto-pulso`) queda solo para el arranque inicial
  (hidratación de fuentes, tope `280` ms) y se desactiva en
  `prefers-reduced-motion: reduce`.
- `.vineta__cristal`: superficie cristalizada (`backdrop-filter: blur(22px) saturate(145%)`,
  borde interior de luz `1px` y reflejo especular que sigue al puntero en la
  viñeta activa). `#local` usa cristal ahumado oscuro y `#equipo-contacto`
  usa cristal dividido 50/50.

## Navegación y carga cinemática (`app.js`)

- **Escritorio (`>= 901 px`):** marco `100dvh` con peek lateral
  (`--vineta-ancho: min(84vw, 1180px)`). La rueda vertical del mouse o el gesto
  horizontal del trackpad avanzan o retroceden una viñeta por gesto con GSAP,
  escala/opacidad de profundidad en las viñetas vecinas y paralaje de las 10
  capas del minilogo. También navegan el clic en las viñetas laterales, las
  anclas del nav, `ArrowLeft` / `ArrowRight` y los botones de `.guia`.
- **Carga por bloques (`[data-bloque]`):** al deslizar en cualquier sentido, un
  timeline GSAP por viñeta anima los 78 bloques marcados en orden DOM: estado
  inicial `y: -24`, `x: dir * 10`, `opacity: 0` y `scale: 0.985`; entrada con
  `paso = min(0.085, 0.62 / (n - 1))`, duración `0.56 s` y ease `power3.out`.
  Los titulares `[data-letras]` (caracteres o palabras) siguen cayendo desde
  `.palabra-mascara` con duración `0.5 s` y conservan `aria-label` completo. El
  timeline completo dura `~1.0-1.2 s`, coherente con `COOLDOWN = 1200`.
  `mostrarTodo()` deja todo visible y sin estilos inline en móvil,
  `prefers-reduced-motion`, resize y sin GSAP.
- **Redacción cinética en vivo:** cortina de tinta GSAP que alterna los 4 datos
  personales de ejemplo por sus marcadores, con pausa al hover/foco y botón
  manual accesible.
- **Visor de pasos (`#como-funciona` -> `#visor-paso`):** cada `li.paso` suma
  `figure.paso__demo` con `button.paso__demo-btn[data-paso-demo=N]`, que
  muestra el GIF del paso (`<picture>` con poster `.png` para reduced-motion) y
  abre el visor. El visor contiene 3 `figure.escena-paso[data-escena]` con
  `<picture>` GIF/PNG, caja `min(100%, 680px)`, pestañas `1`/`2`/`3`, título,
  nota y cierre con `Escape` o clic en el fondo; cambia con flechas, bloquea la
  rueda de fondo mientras está abierto, devuelve el foco al disparador y marca
  `aria-expanded` en todos los disparadores del paso abierto.
- **Animaciones por defecto y botón en la cabecera:** las animaciones quedan
  activadas por defecto, también si el SO pide `prefers-reduced-motion: reduce`
  (el bloque CSS de movimiento reducido se acota con `html:not(.anim--on)`; sin
  JS el `<picture>` sigue sirviendo los posters PNG). Junto al logotipo está
  `button.anima-toggle[data-toggle-animaciones]` ("Animaciones sí/no",
  `aria-label="Animaciones"` y `aria-pressed`), que enciende o apaga: agrega o
  quita `html.anim--on`, cambia los `<img>` de `.paso__demo`/`.escena-paso`
  entre GIF y poster PNG (`aplicarGifs()`), divide titulares, arranca o detiene
  el auto-ciclo de portada y relanza la cascada (`animarContenidoVineta`) en la
  viñeta actual; al apagar llama a `mostrarTodo()`. La preferencia vive en
  `localStorage` (`aponym-animaciones`, "1"/"0", solo local, sin cookies).
  `quieto()` devuelve true cuando están apagadas. Responsive: etiqueta corta
  ("Anim. sí") bajo 1300 px, sin enlaces de nav bajo 1140 px y solo punto bajo
  370 px; la regla que oculta enlaces del nav en móvil se acota a
  `body.es-galeria`, así las páginas legales conservan "Volver al inicio".
- **Móvil y tablet (`<= 900 px`):** las viñetas cristalizadas se apilan en
  vertical sobre el fondo difuminado con tabla apilada en `<= 700 px`.
