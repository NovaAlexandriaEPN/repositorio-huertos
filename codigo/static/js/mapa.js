/**
 * Mapa interactivo de huertos del Ecuador (F3).
 *
 * Lee los datos saneados desde json_script (#datos-mapa-huertos), dibuja un
 * marcador por huerto con color y texto de estado, y mantiene la lista HTML
 * generada por el servidor como alternativa accesible y sin conexión.
 */
(function () {
  'use strict';

  var CENTRO_ECUADOR = [-1.831239, -78.183406];
  var ZOOM_ECUADOR = 6;

  function colorCss(variable, respaldo) {
    var valor = getComputedStyle(document.documentElement)
      .getPropertyValue(variable)
      .trim();
    return valor || respaldo;
  }

  function coloresPorEstado() {
    return {
      validado: colorCss('--estado-validado', '#1e6b3a'),
      pendiente: colorCss('--estado-pendiente', '#9a6700'),
      rechazado: colorCss('--estado-rechazado', '#a61c1c'),
    };
  }

  function construirPopup(huerto) {
    var contenedor = document.createElement('div');

    var titulo = document.createElement('strong');
    titulo.textContent = huerto.comunidad;
    contenedor.appendChild(titulo);

    if (huerto.es_propio) {
      var insignia = document.createElement('span');
      insignia.textContent = ' (Tu huerto)';
      contenedor.appendChild(insignia);
    }

    var lista = document.createElement('ul');
    lista.style.margin = '0.35rem 0 0 0';
    lista.style.paddingLeft = '1.1rem';

    var filas = [
      ['Tipo', huerto.tipo],
      ['Provincia', huerto.provincia],
      ['Parroquia', huerto.parroquia],
      ['Plantas', String(huerto.plantas)],
      ['Estado', huerto.estado_texto],
    ];

    filas.forEach(function (par) {
      var item = document.createElement('li');
      var etiqueta = document.createElement('strong');
      etiqueta.textContent = par[0] + ': ';
      item.appendChild(etiqueta);
      item.appendChild(document.createTextNode(par[1]));
      lista.appendChild(item);
    });

    contenedor.appendChild(lista);

    if (huerto.coordenadas_aproximadas) {
      var nota = document.createElement('p');
      nota.style.margin = '0.35rem 0 0 0';
      nota.style.fontSize = '0.85em';
      nota.textContent = 'Ubicación aproximada (~1,1 km).';
      contenedor.appendChild(nota);
    }

    return contenedor;
  }

  function iniciarMapa() {
    var contenedor = document.getElementById('mapa-ecuador');
    var nodoDatos = document.getElementById('datos-mapa-huertos');
    var estado = document.getElementById('mapa-estado');

    if (!contenedor || !nodoDatos) {
      return;
    }

    function mostrarEstado(mensaje) {
      if (estado) {
        estado.textContent = mensaje || '';
      }
    }

    var huertos = [];
    try {
      huertos = JSON.parse(nodoDatos.textContent || '[]');
    } catch (_error) {
      mostrarEstado('No se pudieron leer los datos del mapa. Consulta el listado inferior.');
      return;
    }

    if (typeof window.L === 'undefined' || navigator.onLine === false) {
      mostrarEstado(
        'El mapa interactivo no está disponible sin conexión. Consulta el listado accesible inferior.'
      );
      return;
    }

    contenedor.hidden = false;
    var mapa = window.L.map(contenedor).setView(CENTRO_ECUADOR, ZOOM_ECUADOR);

    var popupAbierto = null;
    mapa.on('popupopen', function (evento) {
      popupAbierto = evento.popup || null;
    });
    mapa.on('popupclose', function () {
      popupAbierto = null;
    });

    contenedor.addEventListener('keydown', function (evento) {
      if (evento.key !== 'Escape' && evento.key !== 'Esc') {
        return;
      }
      if (!popupAbierto) {
        return;
      }
      var origen = popupAbierto._source;
      mapa.closePopup();
      if (origen && typeof origen.getElement === 'function') {
        var nodo = origen.getElement();
        if (nodo && typeof nodo.focus === 'function') {
          nodo.focus();
        }
      }
    });

    var avisoSinTeselas = false;
    var capaOsm = window.L.tileLayer(
      'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
      {
        maxZoom: 19,
        referrerPolicy: 'strict-origin-when-cross-origin',
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      }
    );

    capaOsm.on('tileerror', function () {
      if (!avisoSinTeselas) {
        avisoSinTeselas = true;
        mostrarEstado(
          'No se pudo cargar el fondo del mapa desde OpenStreetMap. Consulta el listado accesible inferior.'
        );
      }
    });

    capaOsm.addTo(mapa);

    var colores = coloresPorEstado();
    var puntos = [];

    huertos.forEach(function (huerto) {
      var color = colores[huerto.estado] || '#374151';
      var marcador = window.L.circleMarker([huerto.latitud, huerto.longitud], {
        radius: huerto.es_propio ? 10 : 8,
        color: huerto.es_propio ? '#111827' : color,
        weight: huerto.es_propio ? 3 : 2,
        fillColor: color,
        fillOpacity: 0.85,
      });

      var textoTooltip = huerto.comunidad + ' — ' + huerto.estado_texto;
      if (huerto.es_propio) {
        textoTooltip += ' (Tu huerto)';
      }

      marcador.bindTooltip(textoTooltip);
      marcador.bindPopup(construirPopup(huerto));
      marcador.addTo(mapa);
      puntos.push([huerto.latitud, huerto.longitud]);
    });

    if (puntos.length === 1) {
      mapa.setView(puntos[0], 11);
    } else if (puntos.length > 1) {
      mapa.fitBounds(puntos, { padding: [32, 32], maxZoom: 12 });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', iniciarMapa);
  } else {
    iniciarMapa();
  }
})();
