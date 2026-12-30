# AGENTS.md - aponym-web

Sitio estatico de aponym.cl. Repo publico, sin build.

- **Modo directo.**
- **Stack:** HTML y CSS con 9 vinetas cristalizadas horizontales en escritorio (`>= 901 px`, peek lateral, rueda vertical/trackpad, carga por bloques GSAP con `[data-bloque]` y fondo atmosferico con 10 instancias difuminadas del minilogo oficial `assets/minilogo.png`). Paleta oficial "Azul de archivo", fuentes auto-hospedadas en `assets/fonts/` (`Newsreader`, `Inter`, `JetBrains Mono`) y GSAP local (`vendor/` + `app.js`). GIFs de pasos con poster PNG en `assets/pasos/` (visor `#visor-paso`). Flujo vertical en movil/tablet (`<= 900 px`). Cero CDN, cero recursos externos.
- **Minilogo oficial:** `assets/minilogo.png` (`640x532`, fusion A+Y transparente en tinta `#13202A`, usado tambien en el sello APY) y difuminados `minilogo-blur-sm.png` / `minilogo-blur-md.png`; se regeneran con `python herramientas\preparar_logo.py ["ruta JPEG"]` desde el JPEG 2048x2048 de Gemini (por defecto `C:\Users\dpint\Downloads\Gemini_Generated_Image.jpeg`).
- **Pasos:** `python herramientas\generar_gifs.py` (solo Pillow + stdlib) regenera los 3 GIF y posters PNG de `assets/pasos/` (`720x450`, paleta fija unica).
- **Paginas:** `index.html`, `privacidad.html`, `eula.html`, `404.html`; estilos en `estilos.css`; imagenes y fuentes en `assets/`; scripts en `vendor/` y `app.js`.
- **Diseno:** reglas y tokens en `DESIGN.md`.
- **Gate:** `python herramientas/verificar_sitio.py`.
- **Workflow:** `check.ps1` de `AGENC-IA\herramientas\workflow-dev`.
- **Tipografia:** comillas rectas y guion `-`; nada de comillas curvas, angulares, guion largo ni puntos suspensivos tipograficos.
- **Privacidad:** sin analytics, cookies, formularios, CDNs ni datos personales; contacto por `mailto:` y WhatsApp.
- **EULA:** si cambia el del producto, regenerar con `python herramientas/eula_html.py`.
- **Deploy:** GitHub Pages desde `main`; el dominio se sirve con `CNAME`.
- **Commits:** solo con indicacion explicita de Damian.
