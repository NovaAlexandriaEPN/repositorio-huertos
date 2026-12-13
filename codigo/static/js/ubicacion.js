/**
 * Selector interactivo de coordenadas para el configurador del huerto (F2).
 *
 * Mejora progresiva: sin JavaScript o sin conexión al mapa de OpenStreetMap,
 * los campos numéricos de latitud y longitud siguen funcionando con normalidad.
 */
(function () {
  'use strict';

  var CENTRO_ECUADOR = [-1.831239, -78.183406];
  var ZOOM_ECUADOR = 6;
  var ZOOM_DETALLE = 14;

  var LAT_MIN = -5.1;
  var LAT_MAX = 1.7;
  var LON_MIN = -92.1;
  var LON_MAX = -75.1;

  function estaEnRangoEcuador(lat, lon) {
    return lat >= LAT_MIN && lat <= LAT_MAX && lon >= LON_MIN && lon <= LON_MAX;
  }

  function formatearCoordenada(valor) {
    return Number(valor).toFixed(6);
  }

  function leerNumero(input) {
    if (!input) {
      return null;
    }
    var texto = String(input.value || '').trim();
    if (!texto) {
      return null;
    }
    var numero = Number(texto);
    return Number.isFinite(numero) ? numero : null;
  }

  function iniciarSelectorUbicacion() {
    var contenedor = document.getElementById('mapa-ubicacion');
    if (!contenedor) {
      return;
    }

    var idLat = contenedor.getAttribute('data-lat-input') || 'id_latitud';
    var idLon = contenedor.getAttribute('data-lon-input') || 'id_longitud';
    var inputLat = document.getElementById(idLat);
    var inputLon = document.getElementById(idLon);
    var botonGeolocalizar = document.getElementById('btn-usar-ubicacion');
    var botonLimpiar = document.getElementById('btn-limpiar-ubicacion');
    var estado = document.getElementById('ubicacion-estado');

    if (!inputLat || !inputLon) {
      return;
    }

    function mostrarEstado(mensaje) {
      if (estado) {
        estado.textContent = mensaje || '';
      }
    }

    var mapa = null;
    var marcador = null;

    function actualizarMarcador(lat, lon, centrar) {
      if (!mapa) {
        return;
      }
      if (marcador) {
        marcador.setLatLng([lat, lon]);
      } else {
        // Texto alternativo en español; Leaflet pone «Marker» por defecto (D4).
        marcador = window.L.marker([lat, lon], { alt: 'Ubicación del huerto' }).addTo(mapa);
      }
      if (centrar) {
        mapa.setView([lat, lon], Math.max(mapa.getZoom(), ZOOM_DETALLE));
      }
    }

    function fijarCoordenadas(lat, lon, centrar, origen) {
      inputLat.value = formatearCoordenada(lat);
      inputLon.value = formatearCoordenada(lon);
      actualizarMarcador(lat, lon, centrar);

      if (!estaEnRangoEcuador(lat, lon)) {
        mostrarEstado(
          'Las coordenadas seleccionadas están fuera del rango del Ecuador ' +
            '(latitud entre -5.1 y 1.7; longitud entre -92.1 y -75.1).'
        );
      } else if (origen === 'geolocalizacion') {
        mostrarEstado('Ubicación obtenida desde el navegador.');
      } else if (origen === 'mapa') {
        mostrarEstado('Ubicación seleccionada en el mapa.');
      }
    }

    // Mostrar controles que solo tienen sentido con JavaScript.
    if (botonGeolocalizar) {
      botonGeolocalizar.hidden = false;
    }
    if (botonLimpiar) {
      botonLimpiar.hidden = false;
    }

    // Inicializar mapa solo si Leaflet cargó y hay conexión.
    if (typeof window.L !== 'undefined' && navigator.onLine !== false) {
      contenedor.hidden = false;
      mapa = window.L.map(contenedor).setView(CENTRO_ECUADOR, ZOOM_ECUADOR);

      var avisoSinTeselas = false;
      // OpenStreetMap exige saber qué sitio pide las teselas (cabecera Referer).
      // Django envía Referrer-Policy: same-origin, que la omite; para las teselas
      // se envía solo el origen del sitio, nunca la ruta de la página.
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
            'No se pudo cargar el fondo del mapa. Puedes escribir las coordenadas manualmente.'
          );
        }
      });

      capaOsm.addTo(mapa);

      mapa.on('click', function (evento) {
        fijarCoordenadas(evento.latlng.lat, evento.latlng.lng, false, 'mapa');
      });

      var latInicial = leerNumero(inputLat);
      var lonInicial = leerNumero(inputLon);
      if (latInicial !== null && lonInicial !== null) {
        actualizarMarcador(latInicial, lonInicial, true);
      }
    } else if (navigator.onLine === false) {
      mostrarEstado(
        'Sin conexión para cargar el mapa. Puedes escribir la latitud y longitud manualmente.'
      );
    }

    function sincronizarDesdeCampos() {
      var lat = leerNumero(inputLat);
      var lon = leerNumero(inputLon);
      if (lat === null && lon === null) {
        if (marcador && mapa) {
          mapa.removeLayer(marcador);
          marcador = null;
        }
        mostrarEstado('');
        return;
      }
      if (lat !== null && lon !== null) {
        actualizarMarcador(lat, lon, true);
        if (!estaEnRangoEcuador(lat, lon)) {
          mostrarEstado(
            'Las coordenadas ingresadas están fuera del rango del Ecuador.'
          );
        } else {
          mostrarEstado('');
        }
      }
    }

    inputLat.addEventListener('change', sincronizarDesdeCampos);
    inputLon.addEventListener('change', sincronizarDesdeCampos);

    if (botonLimpiar) {
      botonLimpiar.addEventListener('click', function () {
        inputLat.value = '';
        inputLon.value = '';
        if (marcador && mapa) {
          mapa.removeLayer(marcador);
          marcador = null;
        }
        mostrarEstado('Ubicación borrada.');
      });
    }

    if (botonGeolocalizar) {
      botonGeolocalizar.addEventListener('click', function () {
        if (!navigator.geolocation) {
          mostrarEstado(
            'Tu navegador no permite obtener la ubicación automáticamente. ' +
              'Puedes elegir un punto en el mapa o escribir las coordenadas.'
          );
          return;
        }

        botonGeolocalizar.disabled = true;
        mostrarEstado('Obteniendo tu ubicación actual...');

        navigator.geolocation.getCurrentPosition(
          function (posicion) {
            botonGeolocalizar.disabled = false;
            fijarCoordenadas(
              posicion.coords.latitude,
              posicion.coords.longitude,
              true,
              'geolocalizacion'
            );
          },
          function (error) {
            botonGeolocalizar.disabled = false;
            if (error && error.code === error.PERMISSION_DENIED) {
              mostrarEstado(
                'No se otorgó permiso de ubicación. Puedes hacer clic en el mapa o escribir las coordenadas manualmente.'
              );
            } else if (error && error.code === error.TIMEOUT) {
              mostrarEstado(
                'Se agotó el tiempo para obtener la ubicación. Intenta de nuevo o ingresa las coordenadas manualmente.'
              );
            } else {
              mostrarEstado(
                'No se pudo determinar tu ubicación. Puedes hacer clic en el mapa o escribir las coordenadas manualmente.'
              );
            }
          },
          {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 0,
          }
        );
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', iniciarSelectorUbicacion);
  } else {
    iniciarSelectorUbicacion();
  }
})();
