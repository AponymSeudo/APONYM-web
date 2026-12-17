/* carril.js - rueda vertical sobre el carril horizontal de escritorio.
   Sin dependencias. Solo actua en pantallas >= 901 px con main.carril. */
(function () {
  "use strict";

  var carril = document.querySelector("main.carril");
  if (!carril) return;

  var UMBRAL = 24;       // px acumulados para avanzar una vineta
  var SILENCIO = 140;    // ms sin rueda que cierran un gesto

  var acumulado = 0;
  var finGesto = 0;
  var pasoDado = false;
  var reducido = window.matchMedia("(prefers-reduced-motion: reduce)");

  function enEscritorio() {
    return window.matchMedia("(min-width: 901px)").matches;
  }

  function vinetas() {
    var lista = [];
    for (var i = 0; i < carril.children.length; i++) {
      if (carril.children[i].classList.contains("vineta")) lista.push(carril.children[i]);
    }
    return lista;
  }

  function paso() {
    var v = vinetas();
    if (v.length < 2) return 0;
    return v[1].getBoundingClientRect().left - v[0].getBoundingClientRect().left;
  }

  function deltaVertical(evento) {
    var d = evento.deltaY;
    if (evento.deltaMode === 1) d *= 16;
    else if (evento.deltaMode === 2) d *= carril.clientHeight;
    return d;
  }

  function puedeScrollInterno(nodo, direccion) {
    while (nodo && nodo !== carril) {
      if (nodo.nodeType === 1) {
        var estilo = window.getComputedStyle(nodo);
        var vertical = estilo.overflowY;
        if ((vertical === "auto" || vertical === "scroll") &&
            nodo.scrollHeight > nodo.clientHeight + 1) {
          if (direccion > 0 && nodo.scrollTop + nodo.clientHeight < nodo.scrollHeight - 1) return true;
          if (direccion < 0 && nodo.scrollTop > 1) return true;
        }
      }
      nodo = nodo.parentElement;
    }
    return false;
  }

  carril.addEventListener("wheel", function (evento) {
    if (evento.defaultPrevented || evento.ctrlKey || evento.metaKey || evento.shiftKey) return;
    if (!enEscritorio()) return;

    var dy = deltaVertical(evento);
    var dx = evento.deltaX || 0;
    if (Math.abs(dy) <= Math.abs(dx)) return; // gesto horizontal: scroll nativo del carril

    var ahora = performance.now();
    if (ahora > finGesto) {
      acumulado = 0;
      pasoDado = false;
    }
    finGesto = ahora + SILENCIO;

    if (pasoDado) {
      evento.preventDefault();
      return;
    }

    var direccion = dy > 0 ? 1 : -1;
    if (puedeScrollInterno(evento.target, direccion)) {
      acumulado = 0;
      return;
    }

    acumulado += dy;
    if (Math.abs(acumulado) < UMBRAL) {
      evento.preventDefault();
      return;
    }

    var sentido = acumulado > 0 ? 1 : -1;
    var v = vinetas();
    var pasoActual = paso();
    if (!pasoActual || !v.length) return;

    var indice = Math.round(carril.scrollLeft / pasoActual);
    var destino = indice + sentido;
    if (destino < 0 || destino >= v.length) {
      acumulado = 0;
      return; // extremo del carril: no consumir el evento
    }

    evento.preventDefault();
    acumulado = 0;
    pasoDado = true;
    carril.scrollTo({
      left: destino * pasoActual,
      behavior: reducido.matches ? "auto" : "smooth"
    });
  }, { passive: false });
})();
