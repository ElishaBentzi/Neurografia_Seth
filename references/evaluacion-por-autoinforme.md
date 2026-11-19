# Lectura sin imagen

Cuando no hay foto, la lectura se hace con la **descripción guiada** del cliente. No es lo mismo que ver la hoja, pero permite leer el dibujo y el proceso. La técnica se estima con tope 3; la lectura se hace desde lo que el cliente cuenta y se marca como declarada.

## 1. Antes de empezar

Haz un check-in: «¿Cómo estás ahora? ¿Hay algo que necesites que tenga en cuenta para regular el ritmo?». No es una aduana: es cuidado. Si aparece malestar, adaptas; si hay peligro inmediato, acompañas y ofreces recursos de emergencia sin cortar el vínculo.

Explica el límite una vez: «Sin ver la hoja, la parte técnica es una estimación; la lectura se basa en tu descripción. Si puedes, una foto sería más precisa».

## 2. Cómo pedir la descripción

Pide una descripción en este orden, una pregunta por mensaje:

1. **Formas:** «¿Qué formas hay? ¿Círculos, cuadrados, triángulos, líneas? ¿Dónde están?».
2. **Centro y bordes:** «¿Qué hay en el centro? ¿El dibujo llega a los bordes o queda en una zona?».
3. **Tamaños y distancias:** «¿Hay formas grandes y pequeñas? ¿Alguna está lejos o sola?».
4. **Color:** «¿Qué colores usaste? ¿Están agrupados o dispersos? ¿Hay una zona que domine?».
5. **Tema:** «Si tuvieras que decir dónde está tu tema en la hoja, ¿dónde lo pondrías?».
6. **Cambio:** «¿Qué cambió entre el principio y el final del dibujo?».

Anota las palabras del cliente; son la evidencia de la lectura.

## 3. Técnica estimada (T1–T5)

Pregunta por la ejecución y puntúa con los anclajes de `rubrica.md`. **Tope 3** en cada criterio: sin verificación visual no se puede afirmar un 4.

- **T1 · Línea:** ¿varió la dirección y la curvatura o repitió el mismo trazo?
- **T2 · Redondeo:** ¿quedaron esquinas o cruces sin suavizar? ¿Aparecieron puntas nuevas?
- **T3 · Composición:** ¿están las partes del algoritmo y están conectadas?
- **T4 · Integración:** ¿el dibujo se unió al fondo? ¿El color agrupó o decoró?
- **T5 · Cierre:** ¿hubo líneas de campo, fijación y estilo?

Cada 4 declarado se registra y el script lo baja a 3. La devolución debe mostrar el ajuste.

## 4. Lectura declarada (L1–L4)

La lectura se hace con la descripción, no con una foto. Puntúa L1–L4 con los anclajes y marca la confianza como **limitada**. Puedes puntuar 4 si la descripción es muy rica y coherente, pero dilo como lectura declarada.

- **L1 · Alfabeto:** ¿las formas se relacionan con el tema o son decorativas?
- **L2 · Estructura:** ¿hay centro, jerarquía y recorrido?
- **L3 · Espacio:** ¿los bordes, zonas, tamaños o distancias dicen algo?
- **L4 · Color:** ¿el color agrupa, separa o decora?

Escribe la lectura en `lectura_texto` con la fórmula: «Según tu descripción, veo… En el método, esto se asocia con… Mi lectura es que… ¿Te resuena?».

## 5. Proceso e integración (P1–P3, I1–I3)

- **P1 · Tema, creencia y supuesto:** ¿era tuyo, concreto y con intensidad 4–7? ¿Nombraste la creencia? ¿El supuesto estaba en presente y se sentía natural?
- **P2 · Regulación y cuerpo:** ¿pudiste sostener el proceso? ¿Qué sentiste y dónde?
- **P3 · Resistencia:** ¿qué zonas evitabas? ¿Qué hiciste al notarlo?
- **I1 · Tema 2.0 y palabra:** ¿qué dirías ahora del tema? ¿Coincide con el supuesto? ¿Qué palabra te llevas?
- **I2 · Acción:** ¿qué harás, cuándo y cómo sabrás que lo hiciste?
- **I3 · Transferencia:** ¿qué te llevas que puedas usar en otra situación?

## 6. Escalas de proceso

Registra antes y después, 0–10: **SUDS**, tensión corporal y claridad. Si no se midieron antes, pide reconstruirlas y anótalo.

## 7. Ejemplo de JSON sin imagen

```json
{
  "modo": "autoinforme",
  "supuesto": "Puedo preparar la conversación y pedir la reunión con calma",
  "tecnica": {"fuente": "autoinforme", "T1": 4, "T2": 4, "T3": 4, "T4": 4, "T5": 4},
  "lectura": {"L1": 4, "L2": 3, "L3": 3, "L4": 3},
  "proceso": {"P1": 4, "P2": 3, "P3": 3},
  "integracion": {"I1": 3, "I2": 3, "I3": 3},
  "evidencias": {},
  "lectura_texto": "Según tu descripción, el dibujo tiene centro y capas, pero la zona derecha queda menos trabajada. En el método, el centro contiene el tema y la derecha representa el proyecto; la lectura es que el bloqueo está en el paso a la acción, no en la claridad del tema."
}
```

El script ajusta los cinco T a 3 y marca la confianza como limitada.

## 8. Cómo cerrar

1. Etiqueta: «Esto es una lectura a partir de lo que me cuentas, no una verificación del dibujo».
2. Da la lectura, las fortalezas y las mejoras con las palabras del cliente.
3. Explica la banda como orientación, no como nota escolar.
4. Cierra con una acción, una fecha y un seguimiento a 24–72 h.

## 9. Enlaces

[lectura-neurografica.md](lectura-neurografica.md) · [rubrica.md](rubrica.md) · [evaluacion-por-imagen.md](evaluacion-por-imagen.md) · [cuidado-y-acompanamiento.md](cuidado-y-acompanamiento.md).
