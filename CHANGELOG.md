# Changelog

## 2026-12-17

- Rueda del mouse en el carril de escritorio: `carril.js` (script local, sin dependencias) mapea la rueda vertical a las viñetas horizontales, una por gesto, con el snap y el suavizado del carril; respeta reduced-motion, el scroll interno de las viñetas y los gestos horizontales. Se carga en `index.html` y en `eula.html` (generado por `eula_html.py`). El gate admite solo `carril.js` y rechaza scripts inline. El motor de scroll-craft no se incorpora. `DESIGN.md`, `AGENTS.md`, `README.md` y `LEEME.md` al dia.

## 2026-12-16

- Escritorio (>= 901 px): viñetas de vidrio con peek (`--vineta-ancho: min(85vw, 1180px)`, `scroll-snap-align: center`, vecina visible a los costados), animaciones ligadas al scroll en CSS puro (`view-timeline: --vineta inline` con 4 niveles escalonados + barra de progreso `scroll-timeline: --carril inline` bajo la cabecera, con `@supports` y fallback completo en `prefers-reduced-motion`), acabado de vidrio con especular diagonal, tinte leve por zona, luz interior y panel ahumado en `#local` (sin blur anidado en tarjetas internas; los botones fantasma conservan su blur propio), nav en pastillas + CTA rellena y controles en grilla fija alineados a `--panel-pad`. Movil y tablet (<= 900 px) intactos. Sin JavaScript.
- Condiciones de uso: `eula.html` pasa a carril de 10 viñetas (portada + 9 secciones) con el mismo vidrio, peek, controles y animacion que el inicio; se regenera con `python herramientas\eula_html.py` desde `docs/EULA.md` (version 0.6.0-rc10), que ahora une listas y negritas multilinea, sanea la tipografia y emite `--barra-inicio: 0.1`. El armazon del carril se limita con `body:has(> main.carril)` para que `privacidad.html` y `404.html` recuperen su flujo normal en escritorio (antes quedaban recortadas por el `body` bloqueado). `DESIGN.md` documenta la pagina y el runbook.
- Escritorio (>= 901 px): la landing pasa a un carril horizontal de 9 vinetas de vidrio con `scroll-snap`, anclas del nav, flechas anterior/siguiente y teclado; en movil y tablet (<= 900 px) sigue el documento vertical. Sin JavaScript.
- Accesibilidad: skip link, blancos tactiles de 44 px en <= 900 px, `:active` en botones y controles, hovers bajo `(hover: hover) and (pointer: fine)`, reduced-motion con snap sin smooth.
- Se agrega `DESIGN.md` (reglas de vidrio, movimiento y QA, creditos y runbook de Playwright CLI) y se actualiza `AGENTS.md`.

## 2026-12-07

- Avisos de la landing: el parrafo de alcance y la nota de limites pasan a tarjeta editorial con etiqueta, titulo serif y lista numerada; el texto se divide en tres comprobaciones sin perder ninguna advertencia. Se retira `.seccion__alerta`.

## 2026-12-06

- EULA: regenerado desde `docs/EULA.md`; tipografia saneada (comillas rectas, guion `-`, cursivas) y el gate ahora revisa `eula.html`.
- EULA: el texto del sitio pasa a la version 0.6.0-rc2 de la fuente, con la clausula de respaldo al desinstalar.
- Tabla comparativa: "Riesgo de exponer datos" pasa a "Menor, con la llave local" para no leerse como riesgo absoluto.
- Se agregan `AGENTS.md` (modo directo), `README.md` y `CHANGELOG.md` para los gates 0 y 6 del workflow-dev.
- (`e09cf5a`) Landing de cumplimiento 21.719: seccion nueva, limites del producto y claim de la llave corregido.

## 2026-12-05

- (`15e0007`) Vigencia de la Ley 21.719 al 15-10-2027 por la Ley 21.855.
