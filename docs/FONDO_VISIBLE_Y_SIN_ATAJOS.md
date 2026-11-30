# Fondo original conservado, sin combinaciones añadidas

## Corrección de alcance

El usuario pidió mejorar el fondo existente, no sustituirlo con arte generado.
Se elimina `quarantine_street.png`, `TitleBackdrop` y la prueba específica de la
ilustración, junto con su paso de CI. No se incluye ninguna imagen nueva.

`QuarantineSceneRenderer.java` y `TextureAssets.java` se restauran exactamente
al contenido anterior a esa sustitución (commit `8ef4a8f`). La portada recupera
su cielo, edificios, luces, nieblas, calle, partículas y efectos procedurales
originales, sin depender de una textura alternativa. Las hojas fuera de partida
recuperan también su render anterior; dentro de partida permanece el velo fijo.
Esta corrección restaura el fondo: no se presenta como una mejora visual nueva.

## Cambios que se conservan

- La biblioteca ya no captura Ctrl+F, Ctrl+L, Alt+flechas, Espacio, Home/End o
  PageUp/PageDown para acciones especiales. Escape vuelve a su navegación normal;
  el botón X limpia los filtros.
- Permanecen todos los botones, la rueda, el foco/activación nativos y la edición
  normal de texto (incluido copiar/pegar). Enter en el campo de enlace sigue
  enviándolo, sin cancelar una descarga por repetición de tecla.
- Las herramientas retiran su paginación especial por teclado.
- «Mundos» tiene un botón arriba a la izquierda en lugar de Ctrl+S. En ventanas
  estrechas se representa como icono con tooltip.
- Se retira el estado cinematográfico muerto y su pista F10, sin cambiar las
  guardas de la inspección modal existente.

## Validación y límites

La suite de biblioteca comprueba 80 geometrías y seis flujos de experiencia con
36 aserciones, incluida la retirada de atajos y el funcionamiento por botones.
Se comprueba además por comparación de contenido que los dos archivos del fondo
son idénticos a `8ef4a8f` y que no queda ninguna referencia al renderizador o a la
imagen retirados en el código ni en los workflows.

Las pruebas locales usan Java 17/ECJ y dobles de Minecraft/GUI/audio. No son una
captura ni una validación visual dentro del modpack. No se publica una release
ni se cambia el instalador en esta corrección.
