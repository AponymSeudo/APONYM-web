# AGENTS.md - aponym-web

Sitio estatico de aponym.cl. Repo publico, sin build.

- **Modo directo.**
- **Stack:** HTML y CSS; sin JavaScript, sin dependencias y sin recursos externos.
- **Paginas:** `index.html`, `privacidad.html`, `eula.html`, `404.html`; estilos en `estilos.css`; imagenes en `assets/`.
- **Gate:** `python herramientas/verificar_sitio.py` (enlaces, anclas, terceros, scripts y tipografia).
- **Workflow:** `check.ps1` de `AGENC-IA\herramientas\workflow-dev`.
- **Tipografia:** comillas rectas y guion `-`; nada de comillas curvas, angulares, guion largo ni puntos suspensivos tipograficos.
- **Privacidad:** sin analytics, cookies, formularios ni datos personales; el contacto va por `mailto:` y WhatsApp.
- **EULA:** si cambia el del producto, regenerar con `python herramientas/eula_html.py`.
- **Deploy:** GitHub Pages desde `main`; el dominio se sirve con `CNAME`.
- **Commits:** solo con indicacion explicita de Damian.
