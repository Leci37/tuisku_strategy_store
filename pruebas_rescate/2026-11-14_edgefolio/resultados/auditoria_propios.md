# Borrador: lo visto por mí (para AUDITORIA.md)

- P1 Import devuelve tuisku.eu (INFORME 1.4). Causa: paquete 2d00ddc 18 oct; el cambio de dominio del 25 oct se hizo a mano en
  la tienda y en tuisku_strategy_scripts. Además: pine_TW_b tiene CRLF de origen (generado en Windows); tuisku_strategy_scripts
  guarda LF en git y su manifest.json es del contenido LF; sin .gitattributes, en un clon de Windows (autocrlf) sus ficheros
  tienen CRLF y no casan con su propio manifiesto (sha256 en disco a446ba… vs manifiesto 1f002a…). Lo que se entrega en este
  Windows: CRLF. Formatos del zip: idénticos con CRLF o LF (143/143), así que no rompe nada para quien compra.
- P2 CI roja contra núcleo 0.35 (3 cosas). Ya en INFORME Pendiente 0.
- P3 Novedades · 0 desde el 12 nov; la pestaña y el contador siguen; el paso 1 del recorrido no la nombra.
- P4 Cambios de moneda de ejemplo sin fecha: /api/fx {source: example, date: null}; fx_update sólo días laborables 17:00 →
  arrancada un sábado, ejemplo hasta el lunes 17:00; la página no distingue «≈» de ejemplo. EUR 0.92 fijo.
- P5 Recibo: «entra con este correo» (falta confirmar el correo).
- P6 ?checkout=raro se queda en la barra (sólo cancel se consume). Trivial.
- P7 Kit de pruebas del núcleo: puerto al azar bloqueado por Chromium (1720, ERR_UNSAFE_PORT).
- P8 test_tree supone que no hay levels.json.

Comprobado bien: sin 500 ni trazas en los registros de toda la prueba; 4xx sólo los provocados; rutas raras de /thumbs y
/static → 404; carrito con las 84 de pago y demo20 → 5621 → 1686,30 (70 %), líneas = total; carritos raros → claves;
10.000 ids → errRequest; ?link= desconocido o con HTML → nada, sin inyectar; Descargar todo con un enlace repetido gasta 1;
capturar dos veces → paid_now false; otro navegador → sin enlaces, payer enmascarado; límite de 10 gratis/día igual en
mayúsculas; cabeceras no-store y CSP en todo; cookie de quien compra HttpOnly, Lax, Secure según la sesión; 94/94 árboles sin
errores ni valores sin nombre; 188 páginas en el móvil sin desborde; formatos del zip iguales con CRLF y LF (143/143).
