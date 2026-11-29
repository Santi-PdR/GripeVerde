# Sonidos: botón opcional de Darkest Hours

## Alcance solicitado

Únicamente integrar el acceso que Darkest Hours añade a Sonidos. No portar su
pantalla, sonidos ni lógica, no vincular el mod como dependencia y no exigir
una versión determinada. **Darkest Hours NO está incrustado en GripeVerde**:
lo incluido es el motor del importador de canciones, una función independiente.
Sin Darkest Hours no se crea ni se reserva espacio para su botón.

## Inspección del JAR indicado

Release del usuario:
https://github.com/Santi-PdR/GripeVerde/releases/tag/deps-v1.0.0

- Archivo: `darkesthoursFymserveron-1.0.0.jar`, 221811707 bytes.
- SHA-256: `1fa02ddabdcce7393c8ad48a860ee5c7f1b3a43ad6aacee0e800e06eb1aec44d`.
- `mods.toml`: mod ID **darkesthours**, licencia **All Rights Reserved**.
- Hook: `com.eternalcraft.darkesthours.item.kinetics.guandao.EternalVolumeHooks`.
- Su `Init.Post` crea un `private static Button button` con mensaje vacío y
  tamaño 220×24. **No lo registra como widget/renderable** de la pantalla.
- Lo dibuja manualmente en `ScreenEvent.Render.Post` con la inscripción
  **Volumenes Eternal** y sus efectos propios. Lee X/Y/ancho/alto del botón.
- Maneja el clic primario en `MouseButtonPressed.Pre`, llama al botón original
  y cancela el evento. La acción abre `EternalVolumeScreen` con Sonidos de padre.

Se inspeccionaron ZIP/metadatos y bytecode con `javap` en CI, sin ejecutar el mod.
[Inspección CI 46222281572](https://github.com/Santi-PdR/GripeVerde/actions/runs/46222281572)
y seguimiento de checksums de herramientas en la misma utilidad de inspección.
El archivo grande permanece en temporales del runner, no en Git ni en el JAR.

## Solución

`DarkestHoursSoundCompat` se registra solo en cliente. Antes de tocar una clase
opcional comprueba `ModList.isLoaded("darkesthours")`. No hay imports, dependencia
Gradle, entrada obligatoria en `mods.toml`, llamadas a constructores externos ni
comparaciones de nombre/versión del archivo JAR.

Al terminar la inicialización, y también antes del render con prioridad LOWEST,
recupera por reflexión el botón **que ya creó el propietario**. La pantalla de
Sonidos lo coloca en una fila de 32 px entre la lista nativa y los controles de
GripeVerde. Conserva 24 px de botón y margen para el brillo de su dibujo; limita
el ancho a la hoja y reduce la altura disponible de la lista sin tapar sliders.
Cuando desaparece, restaura el espacio original.

Se registra el mismo objeto únicamente para input/narración (sin otro render),
con nombre accesible si el propietario lo dejó vacío. Se preservan callback,
actividad y visibilidad. El clic sigue pasando por su hook original, que cancela
el evento antes del despacho normal, evitando ejecutarlo dos veces. Tab/Enter
pueden acceder al botón registrado. No se vuelve a dibujar ni se crea otro
botón que abra una pantalla por reflexión.

En resize/reapertura se vuelve a enlazar el objeto actual y se retira el viejo;
no se acumulan listeners. La reflexión falla de forma tolerante si una versión
futura retira/cambia el hook. No se puede garantizar compatibilidad con cambios
arbitrarios: si renombra clase/campo o cambia el mecanismo de dibujo/clic habrá
que revisar el adaptador. Actualizar otras partes del mod sin cambiar ese contrato
no exige recompilar contra cada nuevo JAR.

## Build verificada

Código **7aa5298ebf395de51625247be060b2e46f4d2dc7**:
[CI 46223698961 aprobada](https://github.com/Santi-PdR/GripeVerde/actions/runs/46223698961),
incluyendo Java/Forge, puente opcional y prueba Windows de los ejecutables
extraídos del JAR (sin herramientas en PATH), conversión a Vorbis y eval JS.

- Artefacto: **GripeVerde-jar / 15295415822**, ZIP **157282141 bytes**.
- JAR comprobado en Windows: **157399860 bytes**.
- SHA-256 del **JAR**, calculado por la prueba nativa:
  `7cde20bcba315059ed763ef93441045f50d9773fafab20b06e50c7e97f7661b4`.

```powershell
gh run download 46223698961 --repo Santi-PdR/GripeVerde --name GripeVerde-jar --dir .\candidata-musica
```

Cerrar Minecraft antes de instalar. La release anterior no contiene estos cambios.
Descargar desde esta ejecución, no con el instalador de «última release».

## Regresiones y prueba pendiente

`tools/test_optional_sound_button.py` compila el adaptador real y los métodos de
layout reales con un propietario simulado del mismo tipo. Cubre 35 tamaños,
ausencia, identidad, callback conservado, no doble render, no listeners repetidos,
reemplazo del objeto y devolución del espacio. No sustituye ejecutar Minecraft.

Antes de distribución pública, con el modpack real:

- [ ] Sin Darkest Hours: Sonidos idéntico al anterior, sin botón ni hueco extra.
- [ ] Con el JAR indicado: Volumenes Eternal visible, sin solapamiento con lista,
      botones ni brillo; probar varias escalas GUI y ventanas bajas.
- [ ] Clic primario abre una sola pantalla; cambiar volumen y volver funciona.
- [ ] Tab/Enter/Espacio, rueda de lista, resize y reapertura sin duplicados.
- [ ] Repetir con una actualización del mod externo cuando esté disponible.

No se cambió ni se reempaquetó el mod externo.
