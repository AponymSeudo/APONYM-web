# aponym-web — sitio público de APONYM

Sitio estático de una sola página. Sin framework, sin build, sin dependencias y sin
terceros: HTML, una hoja de estilos, un único script local (`carril.js`) y los PNG
de marca.

## Cómo verlo

Doble clic en `index.html`. Se abre en el navegador; no necesita servidor.

En escritorio (>= 901 px) la página es un carril horizontal de 9 viñetas de
vidrio: se navega con el menú, las flechas anterior/siguiente de cada viñeta, la
rueda del mouse (`carril.js` avanza o retrocede una viñeta por gesto) o el teclado
(flechas con el carril enfocado). En móvil y tablet (<= 900 px) sigue siendo un
documento vertical. Detalle en `DESIGN.md`.

Publicado con GitHub Pages desde `AponymSeudo/APONYM-web` (rama `main`, raíz).
Preview: `https://aponymseudo.github.io/APONYM-web/`.

## Verificar

```
python herramientas\verificar_sitio.py
```

Comprueba que solo exista el script local `carril.js` (sin scripts inline), que no
haya recursos externos, enlaces locales rotos ni caracteres tipográficos prohibidos.

## Archivos

| Archivo | Qué es |
|---|---|
| `index.html` | La landing completa, con la sección de cumplimiento 21.719. |
| `estilos.css` | Toda la hoja de estilos, con la paleta del programa. |
| `carril.js` | Script local único: rueda vertical sobre el carril horizontal en escritorio. |
| `privacidad.html` | Política mínima: sin cookies, sin analítica, sin formularios. |
| `eula.html` | Condiciones de uso. **Generado**: no editar a mano. |
| `herramientas/eula_html.py` | Regenera `eula.html` desde `../ANONIMIZADOR/docs/EULA.md`. |
| `herramientas/verificar_sitio.py` | Gate de enlaces, recursos externos, scripts y tipografía. |
| `DESIGN.md` | Reglas de diseño (vidrio, movimiento, QA), créditos y runbook de Playwright CLI. |
| `assets/` | Wordmark claro y oscuro, isotipo, icono y captura real del panel. |
| `robots.txt` | `Disallow: /` hasta que se autorice publicar. |

Regenerar el EULA cuando cambie el del producto:

```
python herramientas\eula_html.py
```

## Decisiones que tomé para esta primera versión

- **Tipografía del sistema**: Georgia para títulos y Segoe UI para texto, igual que el
  panel. Cero descargas, cero licencias y ninguna petición a terceros. Si más adelante
  quieres un serif propio, se auto-hospeda un `.woff2` y se cambia en una línea.
- **Captura real del panel**, recortada para mostrar solo las dos etapas y las acciones.
  No inventé ninguna interfaz.
- **Sin precios** y **sin nombrar a la Clínica** (regla del brief).
- **Contacto**: correo y WhatsApp tomados del EULA. Si no quieres el teléfono público,
  se borra del `index.html` en un minuto.
- **`noindex` + `robots.txt`**: el sitio no se indexa hasta que lo autorices.

## Pendientes de la primera versión

1. **Dominio**: publicado en `https://aponym.cl` con HTTPS y `www` redirigiendo (05-11).
2. **Revisión de los textos**: hecha el 06-12-2026; el copy de cumplimiento quedó publicado.
3. **Correo**: hoy el contacto es el Gmail personal; cambiar a `contacto@aponym.cl` cuando
   exista el buzón.
4. **Deuda menor de marca**: la carpeta de mapas sigue en %LOCALAPPDATA%\\Anonimizador;
   es invisible para el usuario y se renombra en una pasada aparte (mueve datos reales).
5. **Autorización escrita** si alguna vez se nombra a la Clínica.
6. **Precio**: hoy no hay sección; si lo quieres, va como «a consultar» o cifra.

