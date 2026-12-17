# AGENTS.md - aponym-web

Sitio estatico de aponym.cl. Repo publico, sin build.

- **Modo directo.**
- **Stack:** HTML y CSS, con un unico script local (`carril.js`) para la rueda del mouse sobre el carril; sin dependencias y sin recursos externos.
- **Paginas:** `index.html`, `privacidad.html`, `eula.html`, `404.html`; estilos en `estilos.css`; imagenes en `assets/`.
- **Escritorio (>= 901 px):** `main.carril` es un carril horizontal de vinetas (`scroll-snap-type: x mandatory`): 9 en `index.html` y 10 en `eula.html` (portada + 9 secciones, generado por `herramientas/eula_html.py`), cada una con `div.vineta__panel` de vidrio y flechas anterior/siguiente por anclas. En escritorio, la rueda vertical del mouse avanza o retrocede una vineta por gesto (`carril.js`, cargado por `index.html` y `eula.html`). En movil y tablet (<= 900 px) las paginas siguen siendo documentos verticales; no cambiar su orden ni sus estilos base desde reglas de escritorio. El armazon del carril (body, cabecera, pie) se acota con `body:has(> main.carril)`.
- **Diseno:** reglas, creditos y runbook de verificacion en `DESIGN.md`.
- **Gate:** `python herramientas/verificar_sitio.py` (enlaces, anclas, terceros, scripts y tipografia).
- **Workflow:** `check.ps1` de `AGENC-IA\herramientas\workflow-dev`.
- **Tipografia:** comillas rectas y guion `-`; nada de comillas curvas, angulares, guion largo ni puntos suspensivos tipograficos.
- **Privacidad:** sin analytics, cookies, formularios ni datos personales; el contacto va por `mailto:` y WhatsApp.
- **EULA:** si cambia el del producto, regenerar con `python herramientas/eula_html.py`.
- **Deploy:** GitHub Pages desde `main`; el dominio se sirve con `CNAME`.
- **Commits:** solo con indicacion explicita de Damian.
