document.addEventListener('DOMContentLoaded', function () {
  // Menú móvil
  var nav = document.querySelector('.navbar');
  var toggle = document.querySelector('.nav-toggle');
  if (nav && toggle) {
    toggle.addEventListener('click', function () {
      var abierto = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', abierto ? 'true' : 'false');
    });
  }

  // Buscador del catálogo (filtra en el navegador, sin recargar)
  var buscador = document.querySelector('[data-search]');
  if (buscador) {
    var items = Array.prototype.slice.call(document.querySelectorAll('[data-item]'));
    var contador = document.querySelector('[data-count]');
    var vacio = document.querySelector('[data-empty]');
    var normalizar = function (texto) {
      return texto.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    };
    buscador.addEventListener('input', function () {
      var q = normalizar(buscador.value.trim());
      var visibles = 0;
      items.forEach(function (el) {
        var coincide = normalizar(el.getAttribute('data-item')).indexOf(q) !== -1;
        el.hidden = !coincide;
        if (coincide) visibles++;
      });
      if (contador) contador.textContent = visibles;
      if (vacio) vacio.hidden = visibles !== 0;
    });
  }

  // Contador de caracteres en formularios
  document.querySelectorAll('[data-counter]').forEach(function (campo) {
    var salida = document.querySelector(campo.getAttribute('data-counter'));
    var actualizar = function () { if (salida) salida.textContent = campo.value.length; };
    campo.addEventListener('input', actualizar);
    actualizar();
  });
});
