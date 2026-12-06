# JAR: biblioteca y reproducción Mezcla actualizadas

Candidata nueva generada a petición del usuario. Incluye los cambios de
`BIBLIOTECA_BUSQUEDA_Y_FEEDBACK.md` y `REPRODUCTOR_MEZCLA_Y_ESTADOS.md`, además de
las mejoras de la candidata anterior. Los apartados históricos «sin nuevo JAR»
de esas tandas describen su validación inicial; esta entrega ya las compila.

- [Descarga directa del JAR](https://github.com/Santi-PdR/GripeVerde/releases/download/candidate-c68884c13d0c/gripeverde-0.401.0.jar).
- Fuente exacta: `c68884c13d0c0f0f988b5bc355551036e08c4b10`.
- [CI 47666853809](https://github.com/Santi-PdR/GripeVerde/actions/runs/47666853809):
  build Forge y regresiones, instalador Windows, herramientas embebidas Windows
  y entrega de candidata completados correctamente.
- Prerelease: `candidate-c68884c13d0c`, no draft, sin reemplazar stable/latest.
- Asset GitHub: `841489675`; tamaño exacto: **118.673.929 bytes**.
- SHA-256 de CI, coincidente con el digest del asset en GitHub:
  `772367360716cfea8ec124ed3a6edbe848ba680fa918a3601e1fe41836962ce2`.

Se entrega el mismo artefacto probado, sin recompilación para publicarlo. El tag
fue comprobado contra el commit fuente. No se incorpora un duplicado binario de
118 MB al repositorio. Aunque conserva el nombre `gripeverde-0.401.0.jar`, no es
el JAR de `candidate-ecd167a3eeb7`; sustituirlo, no instalar ambos.

Pendiente prueba visual, de entrada y de reproducción dentro de Minecraft. CI
y las pruebas con motores/dobles no sustituyen esa validación en juego.
