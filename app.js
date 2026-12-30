/* app.js - Vinetas cristalizadas horizontales con rueda del mouse,
   carga por bloques GSAP, paralaje de los minilogos del fondo
   y redaccion cinetica en vivo. Cero peticiones externas. */
(function () {
  "use strict";

  var esEscritorio = window.matchMedia("(min-width: 901px)");
  var tieneGsap = typeof window.gsap !== "undefined";

  /* Animaciones: activadas por defecto. El boton de la cabecera (junto al
     logotipo) las enciende o apaga y la eleccion queda en localStorage,
     solo local (sin cookies ni envios). */
  var CLAVE_ANIM = "aponym-animaciones";
  var animacionesActivas = true;
  try {
    var guardadoAnim = window.localStorage ? window.localStorage.getItem(CLAVE_ANIM) : null;
    if (guardadoAnim === "0") animacionesActivas = false;
  } catch (e) { animacionesActivas = true; }

  function quieto() { return !animacionesActivas; }

  function guardarPreferenciaAnim() {
    try {
      if (window.localStorage) window.localStorage.setItem(CLAVE_ANIM, animacionesActivas ? "1" : "0");
    } catch (e) {}
  }

  if (animacionesActivas) document.documentElement.classList.add("anim--on");

  /* GIFs de los pasos: con animaciones activas van los .gif; en modo quieto
     quedan los posters .png. Se retira el <source> de reduced-motion y el
     <img> manda (src gif o poster). Sin JS, el <picture> sigue igual. */
  var gifsPasos = [];
  (function () {
    var figuras = document.querySelectorAll(".paso__demo picture, .escena-paso picture");
    for (var i = 0; i < figuras.length; i++) {
      var img = figuras[i].querySelector("img");
      var fuente = figuras[i].querySelector('source[media*="prefers-reduced-motion"]');
      if (!img) continue;
      gifsPasos.push({
        img: img,
        gif: img.getAttribute("src"),
        poster: fuente ? fuente.getAttribute("srcset") : img.getAttribute("src")
      });
      if (fuente && fuente.parentNode) fuente.parentNode.removeChild(fuente);
    }
  })();

  function aplicarGifs() {
    for (var i = 0; i < gifsPasos.length; i++) {
      var g = gifsPasos[i];
      var destino = animacionesActivas ? g.gif : g.poster;
      if (g.img.getAttribute("src") !== destino) g.img.setAttribute("src", destino);
    }
  }
  aplicarGifs();

  var arrancarCicloRedaccion = null;
  var pararCicloRedaccion = null;
  var botonAnimaciones = document.querySelector("[data-toggle-animaciones]");
  var estadoAnim = document.querySelector("[data-anim-estado]");

  function pintarBotonAnimaciones() {
    if (botonAnimaciones) botonAnimaciones.setAttribute("aria-pressed", animacionesActivas ? "true" : "false");
    if (estadoAnim) estadoAnim.textContent = animacionesActivas ? "sí" : "no";
  }
  pintarBotonAnimaciones();

  /* ---------- redaccion cinetica en vivo (portada) ---------- */
  var figura = document.querySelector(".redaccion");
  if (figura) {
    var botonAlt = figura.querySelector(".redaccion__alternar");
    var estadoTxt = figura.querySelector("[data-redaccion-estado]");
    var entidades = figura.querySelectorAll(".entidad");
    var enCopia = false;
    var animando = false;
    var pausado = false;
    var temporizador = null;

    function actualizarEtiquetas() {
      figura.setAttribute("data-estado", enCopia ? "copia" : "original");
      if (estadoTxt) estadoTxt.textContent = enCopia ? "Copia para la IA" : "Original";
      if (botonAlt) {
        botonAlt.setAttribute("aria-pressed", enCopia ? "true" : "false");
        botonAlt.textContent = enCopia ? "Ver original" : "Ver copia para la IA";
      }
    }

    function aplicarEstado(nuevoEstado, conAnimacion) {
      if (animando || nuevoEstado === enCopia) return;
      enCopia = nuevoEstado;

      if (!conAnimacion || !tieneGsap || quieto() || !entidades.length) {
        for (var i = 0; i < entidades.length; i++) {
          entidades[i].classList.toggle("is-copia", enCopia);
        }
        actualizarEtiquetas();
        return;
      }

      animando = true;
      var gsap = window.gsap;
      var cortinas = figura.querySelectorAll(".entidad__cortina");
      var tl = gsap.timeline({
        onComplete: function () { animando = false; }
      });

      actualizarEtiquetas();
      tl.set(cortinas, { transformOrigin: "left center", scaleX: 0 })
        .to(cortinas, { scaleX: 1, duration: 0.22, stagger: 0.08, ease: "power2.inOut" })
        .add(function () {
          for (var j = 0; j < entidades.length; j++) {
            entidades[j].classList.toggle("is-copia", enCopia);
          }
        }, "-=0.14")
        .set(cortinas, { transformOrigin: "right center" })
        .to(cortinas, { scaleX: 0, duration: 0.24, stagger: 0.08, ease: "power2.out" });
    }

    function iniciarCiclo() {
      detenerCiclo();
      if (quieto()) return;
      temporizador = window.setInterval(function () {
        if (!pausado && !document.hidden) aplicarEstado(!enCopia, true);
      }, 4800);
    }
    arrancarCicloRedaccion = iniciarCiclo;

    function detenerCiclo() {
      if (temporizador) {
        window.clearInterval(temporizador);
        temporizador = null;
      }
    }
    pararCicloRedaccion = detenerCiclo;

    if (botonAlt) {
      botonAlt.addEventListener("click", function () {
        pausado = true;
        detenerCiclo();
        aplicarEstado(!enCopia, true);
      });
    }

    figura.addEventListener("mouseenter", function () { pausado = true; });
    figura.addEventListener("mouseleave", function () { pausado = false; });
    figura.addEventListener("focusin", function () { pausado = true; });
    figura.addEventListener("focusout", function () { pausado = false; });
    iniciarCiclo();
  }

  /* ---------- tipografia cinetica de titulares y carga por bloques ---------- */
  function textoAccesible(el) {
    var partes = [];
    Array.prototype.slice.call(el.childNodes).forEach(function (nodo) {
      if (nodo.nodeType === 1 && nodo.tagName === "BR") partes.push(" ");
      else partes.push(nodo.textContent || "");
    });
    return partes.join("").replace(/\s+/g, " ").trim();
  }

  function dividirTextoEnSpans(el, modo) {
    if (el.getAttribute("data-dividido") === "1") return;
    var textoPlano = textoAccesible(el);
    if (!textoPlano) return;
    el.setAttribute("aria-label", textoPlano);

    var nodos = Array.prototype.slice.call(el.childNodes);
    var frag = document.createDocumentFragment();

    nodos.forEach(function (nodo) {
      if (nodo.nodeType === 1 && nodo.tagName === "BR") {
        frag.appendChild(document.createElement("br"));
        return;
      }
      if (nodo.nodeType !== 3) {
        frag.appendChild(nodo.cloneNode(true));
        return;
      }

      var partes = nodo.textContent.split(/(\s+)/);
      partes.forEach(function (parte) {
        if (!parte) return;
        if (/^\s+$/.test(parte)) {
          frag.appendChild(document.createTextNode(" "));
          return;
        }
        if (modo === "caracteres") {
          var env = document.createElement("span");
          env.className = "palabra-env";
          env.setAttribute("aria-hidden", "true");
          for (var c = 0; c < parte.length; c++) {
            var masc = document.createElement("span");
            masc.className = "palabra-mascara";
            var unidad = document.createElement("span");
            unidad.className = "letra-unidad";
            unidad.textContent = parte[c];
            masc.appendChild(unidad);
            env.appendChild(masc);
          }
          frag.appendChild(env);
        } else {
          var mascP = document.createElement("span");
          mascP.className = "palabra-mascara";
          mascP.setAttribute("aria-hidden", "true");
          var unidadP = document.createElement("span");
          unidadP.className = "letra-unidad";
          unidadP.textContent = parte;
          mascP.appendChild(unidadP);
          frag.appendChild(mascP);
        }
      });
    });

    el.textContent = "";
    el.appendChild(frag);
    el.setAttribute("data-dividido", "1");
  }

  function prepararTipografia() {
    if (!tieneGsap || quieto()) return;
    var titulares = document.querySelectorAll("[data-letras]");
    for (var i = 0; i < titulares.length; i++) {
      dividirTextoEnSpans(titulares[i], titulares[i].getAttribute("data-letras"));
    }
  }

  var timelinesVineta = [];

  /* Estado inicial de los bloques de una vineta: quedan "arriba y fuera"
     antes de mover la pista, para que la vineta entre ya descargada. */
  function estadoInicialVineta(vineta, direccion) {
    if (!tieneGsap || quieto() || !vineta) return;
    var gsap = window.gsap;
    var dir = direccion === 0 ? 1 : direccion;
    var bloques = vineta.querySelectorAll("[data-bloque]");
    for (var i = 0; i < bloques.length; i++) {
      var bloque = bloques[i];
      if (bloque.hasAttribute("data-letras")) {
        var unidades = bloque.querySelectorAll(".letra-unidad");
        if (unidades.length) {
          gsap.set(unidades, { yPercent: -118, x: dir * 4, opacity: 0 });
          continue;
        }
      }
      gsap.set(bloque, { y: -24, x: dir * 10, opacity: 0, scale: 0.985, transformOrigin: "0% 0%" });
    }
  }

  function prepararEntradaVineta(vineta, idx, dir) {
    if (!tieneGsap || quieto() || !vineta) return;
    if (timelinesVineta[idx]) {
      timelinesVineta[idx].kill();
      timelinesVineta[idx] = null;
    }
    estadoInicialVineta(vineta, dir);
  }

  /* Deja todo visible y sin estilos inline: movil, resize, reduced-motion o sin GSAP. */
  function mostrarTodo() {
    for (var i = 0; i < timelinesVineta.length; i++) {
      if (timelinesVineta[i]) {
        timelinesVineta[i].kill();
        timelinesVineta[i] = null;
      }
    }
    var raiz = document.querySelector(".escenario");
    if (!raiz) return;
    var piezas = raiz.querySelectorAll("[data-bloque], .letra-unidad");
    if (tieneGsap && piezas.length) {
      window.gsap.set(piezas, { clearProps: "transform,opacity,transformOrigin" });
    }
    for (var j = 0; j < piezas.length; j++) {
      piezas[j].style.removeProperty("transform");
      piezas[j].style.removeProperty("opacity");
      piezas[j].style.removeProperty("transform-origin");
    }
  }

  /* Limpia una sola vineta (bloques y unidades visibles, sin estilos inline). */
  function limpiarVineta(vineta, idx) {
    if (!vineta) return;
    if (timelinesVineta[idx]) {
      timelinesVineta[idx].kill();
      timelinesVineta[idx] = null;
    }
    var piezas = vineta.querySelectorAll("[data-bloque], .letra-unidad");
    if (tieneGsap && piezas.length) {
      window.gsap.set(piezas, { clearProps: "transform,opacity,transformOrigin" });
    }
    for (var j = 0; j < piezas.length; j++) {
      piezas[j].style.removeProperty("transform");
      piezas[j].style.removeProperty("opacity");
      piezas[j].style.removeProperty("transform-origin");
    }
  }

  function animarContenidoVineta(vineta, idx, direccion) {
    if (!tieneGsap || quieto() || !vineta) return;
    var gsap = window.gsap;
    var dir = direccion === 0 ? 1 : direccion;

    if (timelinesVineta[idx]) {
      timelinesVineta[idx].kill();
      timelinesVineta[idx] = null;
    }
    estadoInicialVineta(vineta, dir);

    var bloques = vineta.querySelectorAll("[data-bloque]");
    if (!bloques.length) return;
    var n = bloques.length;
    var paso = n > 1 ? Math.min(0.085, 0.62 / (n - 1)) : 0;

    var tl = gsap.timeline({
      onComplete: function () { timelinesVineta[idx] = null; }
    });
    timelinesVineta[idx] = tl;

    for (var i = 0; i < n; i++) {
      var bloque = bloques[i];
      var inicio = i * paso;
      if (bloque.hasAttribute("data-letras")) {
        var unidades = bloque.querySelectorAll(".letra-unidad");
        if (unidades.length) {
          var esCaracteres = bloque.getAttribute("data-letras") === "caracteres";
          var intervalo = esCaracteres
            ? Math.min(0.02, 0.3 / unidades.length)
            : Math.min(0.045, 0.32 / unidades.length);
          tl.to(unidades, {
            yPercent: 0,
            x: 0,
            opacity: 1,
            duration: 0.5,
            stagger: intervalo,
            ease: "power3.out",
            clearProps: "transform,opacity"
          }, inicio);
          continue;
        }
      }
      tl.to(bloque, {
        y: 0,
        x: 0,
        opacity: 1,
        scale: 1,
        duration: 0.56,
        ease: "power3.out",
        clearProps: "transform,opacity"
      }, inicio);
    }
  }

  /* ---------- motor horizontal de vinetas cristalizadas ---------- */
  var escenario = document.querySelector(".escenario");
  var pista = document.querySelector(".carril-pista");
  var vinetas = pista ? pista.querySelectorAll(".vineta") : [];
  var cristales = pista ? pista.querySelectorAll(".vineta__cristal") : [];
  var guiaRelleno = document.querySelector(".guia__relleno");
  var guiaTitulo = document.querySelector("[data-guia-titulo]");
  var btnAnt = document.querySelector('[data-guia="anterior"]');
  var btnSig = document.querySelector('[data-guia="siguiente"]');
  var enlacesNav = document.querySelectorAll('.nav a[href^="#"]:not(.nav__cta)');
  var fondoPiezas = document.querySelectorAll(".fondo-marca__pieza");
  var esqueletoPulso = document.querySelector(".esqueleto-pulso");
  var velocidades = [-140, -240, -180, -300, -160, -220, -120, -260, -190, -280];
  var rotBase = [-12, 9, -6, 15, -16, 8, -14, 11, -8, 14];
  var rotDelta = [14, -12, 10, -18, 16, -10, 14, -12, 10, -16];

  if (escenario && pista && vinetas.length) {
    prepararTipografia();
    if (!quieto() && esEscritorio.matches && tieneGsap) {
      prepararEntradaVineta(vinetas[0], 0, 1);
    }

    var indiceActual = 0;
    var acumulado = 0;
    var bloqueoHasta = 0;
    var finSilencio = 0;
    var visorAbierto = false;
    var UMBRAL = 28;
    var COOLDOWN = 1200; // un gesto cada 1.2s: deja ver la carga por bloques (~1.1s)
    var SILENCIO = 180;

    function indiceDeId(id) {
      if (!id) return -1;
      var objetivo = document.getElementById(id);
      if (!objetivo) return -1;
      for (var i = 0; i < vinetas.length; i++) {
        if (vinetas[i] === objetivo || vinetas[i].contains(objetivo)) return i;
      }
      return -1;
    }

    function paso() {
      if (vinetas.length < 2) return vinetas[0].offsetWidth;
      return vinetas[1].offsetLeft - vinetas[0].offsetLeft;
    }

    function xParaIndice(idx) {
      var anchoVineta = vinetas[0].offsetWidth;
      var margenCentro = (escenario.clientWidth - anchoVineta) / 2;
      return Math.round(margenCentro - idx * paso());
    }

    function actualizarUi(idx) {
      var total = vinetas.length;
      var progreso = total > 1 ? idx / (total - 1) : 1;

      for (var i = 0; i < vinetas.length; i++) {
        vinetas[i].classList.toggle("is-activa", i === idx);
        /* Solo anterior, actual y siguiente activan backdrop-filter */
        vinetas[i].classList.toggle("is-cerca", Math.abs(i - idx) <= 1);
      }

      if (guiaRelleno) {
        var escala = Math.max(1 / total, progreso);
        guiaRelleno.style.transform = "scaleX(" + escala + ")";
      }
      if (guiaTitulo) {
        guiaTitulo.textContent = vinetas[idx].getAttribute("data-sala") || "";
      }
      if (btnAnt) btnAnt.disabled = idx === 0;
      if (btnSig) btnSig.disabled = idx === total - 1;

      document.body.classList.toggle("en-oscuro", vinetas[idx].getAttribute("data-tema") === "oscuro");

      for (var n = 0; n < enlacesNav.length; n++) {
        var href = enlacesNav[n].getAttribute("href");
        var navIdx = href ? indiceDeId(href.slice(1)) : -1;
        var activo = navIdx === idx;
        enlacesNav[n].classList.toggle("is-activo", activo);
        if (activo) enlacesNav[n].setAttribute("aria-current", "true");
        else enlacesNav[n].removeAttribute("aria-current");
      }
    }

    function moverFondo(progreso, inmediato) {
      if (!tieneGsap || quieto()) return;
      var gsap = window.gsap;
      var dur = inmediato ? 0 : 1.05;
      for (var i = 0; i < fondoPiezas.length; i++) {
        var vel = velocidades[i] !== undefined ? velocidades[i] : -180;
        var rb = rotBase[i] !== undefined ? rotBase[i] : 0;
        var rd = rotDelta[i] !== undefined ? rotDelta[i] : 0;
        gsap.to(fondoPiezas[i], {
          x: vel * progreso,
          rotation: rb + rd * progreso,
          duration: dur,
          ease: "power2.out",
          force3D: true,
          overwrite: "auto"
        });
      }
    }

    var navegacion = 0;

    function irAVineta(idx, inmediato, animarTexto) {
      if (!esEscritorio.matches) return;
      navegacion++;
      var token = navegacion;
      var destino = Math.max(0, Math.min(vinetas.length - 1, idx));
      var direccion = destino > indiceActual ? 1 : destino < indiceActual ? -1 : 0;
      var cambio = destino !== indiceActual;
      indiceActual = destino;
      actualizarUi(destino);

      var targetX = xParaIndice(destino);
      var progreso = vinetas.length > 1 ? destino / (vinetas.length - 1) : 1;

      if (tieneGsap && !quieto() && !inmediato) {
        var gsap = window.gsap;
        if (cambio || animarTexto) prepararEntradaVineta(vinetas[destino], destino, direccion);
        gsap.to(pista, {
          x: targetX,
          duration: 0.85,
          ease: "power3.out",
          force3D: true,
          overwrite: "auto",
          onComplete: function () {
            pista.style.transform = "translateX(" + targetX + "px)";
          }
        });
        for (var i = 0; i < cristales.length; i++) {
          (function (cristal, esActiva) {
            gsap.to(cristal, {
              scale: esActiva ? 1 : 0.945,
              opacity: esActiva ? 1 : 0.62,
              duration: 0.72,
              ease: "power3.out",
              force3D: false,
              overwrite: "auto",
              onComplete: esActiva ? function () { gsap.set(cristal, { clearProps: "transform" }); } : undefined
            });
          })(cristales[i], i === destino);
        }
        moverFondo(progreso, false);
        if (cambio || animarTexto) {
          window.setTimeout(function () {
            if (token === navegacion && indiceActual === destino) {
              animarContenidoVineta(vinetas[destino], destino, direccion);
            } else if (indiceActual !== destino) {
              limpiarVineta(vinetas[destino], destino);
            }
          }, cambio ? 140 : 0);
        }
      } else {
        mostrarTodo();
        pista.style.transform = "translateX(" + targetX + "px)";
        for (var k = 0; k < cristales.length; k++) {
          if (k === destino) {
            cristales[k].style.transform = "";
            cristales[k].style.opacity = "1";
          } else {
            cristales[k].style.transform = "scale(0.955)";
            cristales[k].style.opacity = "0.68";
          }
        }
        moverFondo(progreso, true);
        if (animarTexto && tieneGsap && !quieto()) animarContenidoVineta(vinetas[destino], destino, 0);
      }
    }

    function limpiarModoMovil() {
      mostrarTodo();
      pista.style.transform = "";
      for (var i = 0; i < cristales.length; i++) {
        cristales[i].style.transform = "";
        cristales[i].style.opacity = "";
      }
      document.body.classList.remove("en-oscuro");
    }

    /* Rueda del mouse y trackpad */
    escenario.addEventListener("wheel", function (ev) {
      if (!esEscritorio.matches || visorAbierto || ev.ctrlKey || ev.metaKey) return;

      var dx = ev.deltaX || 0;
      var dy = ev.deltaY || 0;
      if (ev.deltaMode === 1) { dx *= 16; dy *= 16; }
      else if (ev.deltaMode === 2) { dx *= 480; dy *= 480; }

      var delta = Math.abs(dx) > Math.abs(dy) ? dx : dy;
      if (Math.abs(delta) < 1) return;

      ev.preventDefault();
      var ahora = performance.now();
      if (ahora > finSilencio) acumulado = 0;
      finSilencio = ahora + SILENCIO;

      if (ahora < bloqueoHasta) return;

      acumulado += delta;
      if (Math.abs(acumulado) < UMBRAL) return;

      var sentido = acumulado > 0 ? 1 : -1;
      acumulado = 0;
      var siguiente = indiceActual + sentido;
      if (siguiente >= 0 && siguiente < vinetas.length) {
        bloqueoHasta = ahora + COOLDOWN;
        irAVineta(siguiente, false, true);
      }
    }, { passive: false });

    /* Clic directo en vinetas laterales */
    for (var v = 0; v < vinetas.length; v++) {
      (function (idx) {
        vinetas[idx].addEventListener("click", function () {
          if (esEscritorio.matches && idx !== indiceActual) {
            irAVineta(idx, false, true);
          }
        });
      })(v);
    }

    /* Controles anterior / siguiente y teclado */
    if (btnAnt) btnAnt.addEventListener("click", function () { irAVineta(indiceActual - 1, false, true); });
    if (btnSig) btnSig.addEventListener("click", function () { irAVineta(indiceActual + 1, false, true); });

    window.addEventListener("keydown", function (ev) {
      if (!esEscritorio.matches || visorAbierto) return;
      var tag = ev.target && ev.target.tagName ? ev.target.tagName.toLowerCase() : "";
      if (tag === "input" || tag === "textarea" || tag === "select") return;
      if (ev.key === "ArrowRight") {
        ev.preventDefault();
        irAVineta(indiceActual + 1, false, true);
      } else if (ev.key === "ArrowLeft") {
        ev.preventDefault();
        irAVineta(indiceActual - 1, false, true);
      }
    });

    /* Enlaces internos del menu y CTAs */
    document.addEventListener("click", function (ev) {
      var enlace = ev.target.closest('a[href^="#"]');
      if (!enlace || !esEscritorio.matches) return;
      var idx = indiceDeId(enlace.getAttribute("href").slice(1));
      if (idx >= 0) {
        ev.preventDefault();
        irAVineta(idx, false, true);
      }
    });

    /* Reflejo especular + deriva vertical sutil de los minilogos al mover el puntero */
    if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
      var derivaY = [];
      if (tieneGsap) {
        for (var f = 0; f < fondoPiezas.length; f++) {
          derivaY.push(window.gsap.quickTo(fondoPiezas[f], "y", { duration: 0.9, ease: "power2.out" }));
        }
      }
      var amplitudes = [14, -10, 18, -14, 12, -16, 10, -12, 16, -10];
      escenario.addEventListener("pointermove", function (ev) {
        if (!esEscritorio.matches || quieto()) return;
        var cristal = cristales[indiceActual];
        if (cristal) {
          var rect = cristal.getBoundingClientRect();
          var mx = ((ev.clientX - rect.left) / rect.width) * 100;
          var my = ((ev.clientY - rect.top) / rect.height) * 100;
          cristal.style.setProperty("--mx", mx.toFixed(1) + "%");
          cristal.style.setProperty("--my", my.toFixed(1) + "%");
        }
        var ny = (ev.clientY / Math.max(1, window.innerHeight)) - 0.5;
        for (var d = 0; d < derivaY.length; d++) {
          derivaY[d](ny * (amplitudes[d] || 12));
        }
      }, { passive: true });
    }

    var resizeTimer = null;
    function sincronizarViewport(primera) {
      if (esEscritorio.matches) {
        irAVineta(indiceActual, true, primera);
      } else {
        limpiarModoMovil();
      }
    }

    window.addEventListener("resize", function () {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(function () { sincronizarViewport(false); }, 80);
    });

    /* Carga inicial con skeleton breve mientras se hidratan las fuentes */
    if (!quieto() && esEscritorio.matches && esqueletoPulso) {
      esqueletoPulso.classList.add("is-visible");
      var iniciado = false;
      function arrancar() {
        if (iniciado) return;
        iniciado = true;
        esqueletoPulso.classList.remove("is-visible");
        sincronizarViewport(true);
      }
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(arrancar);
      }
      window.setTimeout(arrancar, 280);
    } else {
      sincronizarViewport(true);
    }

    /* ---------- visor interactivo animado de pasos (1, 2, 3) ---------- */
    var visor = document.getElementById("visor-paso");
    if (visor) {
      var disparadores = document.querySelectorAll("[data-paso-demo]");
      var tabs = visor.querySelectorAll("[data-paso-tab]");
      var escenas = visor.querySelectorAll("[data-escena]");
      var cierres = visor.querySelectorAll("[data-visor-cerrar]");
      var tituloVisor = document.getElementById("visor-paso-titulo");
      var notaVisor = visor.querySelector("[data-visor-nota]");
      var btnCerrar = visor.querySelector(".visor-paso__cerrar");
      var pasoActivo = 1;
      var origenFoco = null;

      var infoPasos = {
        "1": {
          titulo: "Deja el documento",
          nota: "Arrastra el archivo a 1-DEJA-AQUI y suma nombres poco frecuentes en la lista del caso si hace falta."
        },
        "2": {
          titulo: "APONYM seudonimiza",
          nota: "Procesa en local sin red y entrega copia limpia en DOCX/MD, llave PDF y manifiesto JSON."
        },
        "3": {
          titulo: "Trabaja con la IA y restaura a mano",
          nota: "Envía solo la copia limpia y luego reemplaza cada marcador con Ctrl + H usando tu llave."
        }
      };

      function seleccionarPaso(num) {
        var clave = String(num);
        if (!infoPasos[clave]) return;
        pasoActivo = parseInt(clave, 10);
        if (tituloVisor) tituloVisor.textContent = infoPasos[clave].titulo;
        if (notaVisor) notaVisor.textContent = infoPasos[clave].nota;
        for (var t = 0; t < tabs.length; t++) {
          tabs[t].setAttribute("aria-pressed", tabs[t].getAttribute("data-paso-tab") === clave ? "true" : "false");
        }
        for (var e = 0; e < escenas.length; e++) {
          escenas[e].hidden = escenas[e].getAttribute("data-escena") !== clave;
        }
      }

      function abrirVisor(num, trigger) {
        origenFoco = trigger || null;
        visorAbierto = true;
        visor.hidden = false;
        var clave = String(num);
        for (var d = 0; d < disparadores.length; d++) {
          disparadores[d].setAttribute("aria-expanded", disparadores[d].getAttribute("data-paso-demo") === clave ? "true" : "false");
        }
        seleccionarPaso(clave);
        if (tieneGsap && !quieto()) {
          var caja = visor.querySelector(".visor-paso__caja");
          if (caja) {
            window.gsap.fromTo(
              caja,
              { opacity: 0, y: 12, scale: 0.97 },
              { opacity: 1, y: 0, scale: 1, duration: 0.24, ease: "power2.out", clearProps: "transform,opacity" }
            );
          }
        }
        if (btnCerrar) btnCerrar.focus();
      }

      function cerrarVisor() {
        if (!visorAbierto) return;
        visor.hidden = true;
        visorAbierto = false;
        for (var d = 0; d < disparadores.length; d++) {
          disparadores[d].setAttribute("aria-expanded", "false");
        }
        if (origenFoco && origenFoco.focus) origenFoco.focus();
      }

      for (var d = 0; d < disparadores.length; d++) {
        disparadores[d].addEventListener("click", function () {
          abrirVisor(this.getAttribute("data-paso-demo"), this);
        });
      }
      for (var t = 0; t < tabs.length; t++) {
        tabs[t].addEventListener("click", function () {
          seleccionarPaso(this.getAttribute("data-paso-tab"));
        });
      }
      for (var c = 0; c < cierres.length; c++) {
        cierres[c].addEventListener("click", cerrarVisor);
      }
      window.addEventListener("keydown", function (ev) {
        if (!visorAbierto) return;
        if (ev.key === "Escape") {
          ev.preventDefault();
          cerrarVisor();
        } else if (ev.key === "ArrowRight") {
          ev.preventDefault();
          seleccionarPaso(pasoActivo >= 3 ? 1 : pasoActivo + 1);
        } else if (ev.key === "ArrowLeft") {
          ev.preventDefault();
          seleccionarPaso(pasoActivo <= 1 ? 3 : pasoActivo - 1);
        }
      });
    }

    /* ---------- boton de animaciones de la cabecera ---------- */
    if (botonAnimaciones) {
      pintarBotonAnimaciones();
      botonAnimaciones.addEventListener("click", function () {
        animacionesActivas = !animacionesActivas;
        guardarPreferenciaAnim();
        document.documentElement.classList.toggle("anim--on", animacionesActivas);
        pintarBotonAnimaciones();
        aplicarGifs();
        if (animacionesActivas) {
          prepararTipografia();
          if (arrancarCicloRedaccion) arrancarCicloRedaccion();
          if (tieneGsap && esEscritorio.matches) {
            animarContenidoVineta(vinetas[indiceActual], indiceActual, 0);
          }
        } else {
          if (pararCicloRedaccion) pararCicloRedaccion();
          mostrarTodo();
        }
      });
    }
  }

  /* ---------- indice activo para EULA (eula.html) ---------- */
  var enlacesIndice = document.querySelectorAll('.legal-indice a[href^="#"]');
  if (enlacesIndice.length && "IntersectionObserver" in window) {
    var items = [];
    for (var i = 0; i < enlacesIndice.length; i++) {
      var seccion = document.getElementById(enlacesIndice[i].getAttribute("href").slice(1));
      if (seccion) items.push({ enlace: enlacesIndice[i], seccion: seccion });
    }
    var visibles = {};
    var obs = new IntersectionObserver(function (entradas) {
      for (var e = 0; e < entradas.length; e++) {
        if (entradas[e].isIntersecting) visibles[entradas[e].target.id] = true;
        else delete visibles[entradas[e].target.id];
      }
      for (var k = 0; k < items.length; k++) {
        if (visibles[items[k].seccion.id]) {
          for (var m = 0; m < items.length; m++) {
            var match = m === k;
            items[m].enlace.classList.toggle("is-activo", match);
            if (match) items[m].enlace.setAttribute("aria-current", "true");
            else items[m].enlace.removeAttribute("aria-current");
          }
          return;
        }
      }
    }, { rootMargin: "-20% 0px -62% 0px", threshold: 0 });
    for (var s = 0; s < items.length; s++) obs.observe(items[s].seccion);
  }
})();
