# Lectura con imagen

La imagen permite hacer dos cosas a la vez: **evaluar la ejecución** y **leer el dibujo**. No es solo un chequeo técnico. La foto es la fuente para T1–T5 y L1–L4; el proceso y la integración salen del diálogo.

## 1. Antes de mirar

Haz un check-in breve: «¿Cómo estás ahora? ¿Hay algo que necesites que tenga en cuenta para regular el ritmo?». No es una aduana: es cuidado. Si aparece malestar, adaptas; si hay peligro inmediato, acompañas y ofreces recursos de emergencia sin cortar el vínculo.

Pide consentimiento para analizar la imagen y para guardarla. Trabaja con alias. Si aparece una persona identificable o datos de terceros, no analices la imagen: pide un recorte o pasa a autoinforme.

## 2. Cómo pedir la foto

> «Envíame una foto de la hoja completa, perpendicular, con luz uniforme y sin filtros; si quieres, añade un primer plano de las intersecciones. Que se vean los cuatro bordes. No incluyas personas identificables ni documentos.»

Pide también el algoritmo, el Tema 1.0, las escalas pre/post y, si puedes, una frase del Tema 2.0.

## 3. Observación en cuatro cuadrantes

Recorre la hoja dos veces. Primero un barrido global: bordes, líneas de campo, figura-fondo, grupos de color, zonas vacías, centro. Después, cuadrante a cuadrante: superior izquierdo, superior derecho, inferior izquierdo, inferior derecho.

### La prueba de visión

Antes de puntuar, escribe **5–7 observaciones** en el campo `observaciones` del JSON. Cada una debe nombrar **qué, dónde y cuánto**. Si no llegas a tres, no hay lectura: pide otra foto o pasa a descripción declarada.

| No es una observación | Sí es una observación |
|---|---|
| «El dibujo está bien integrado.» | «El círculo central mide unos 6 cm y está rodeado por 4 cm de blanco; el borde derecho no tiene líneas.» |
| «Hay carga emocional.» | «Ocho cruces sin redondear en el cuadrante inferior izquierdo; en el resto de la hoja hay tres.» |
| «Usó azul y ocre.» | «Dos grupos de azul en la base, separados por una franja blanca; el ocre solo aparece en la figura central.» |
| «Quedó lindo.» | «La línea llega a los cuatro bordes; el trazo se adelgaza en el borde superior.» |

**Lo que la persona ya contó no cuenta.** Si dice «me bloqueo al pedir» y tú escribes «se ve el bloqueo», no observaste: reformulaste. La observación es lo que aparece en la hoja y ella no dijo.

**Las etapas también se observan.** Si recibes varias imágenes del proceso, cada etapa lleva sus propias observaciones; la lectura de la serie compara qué apareció, qué desapareció y qué se movió de zona. Ver [serie-y-etapas.md](serie-y-etapas.md).

| Criterio | Qué buscas | Señal de alerta |
|---|---|---|
| **T1 · Línea** | curvatura y dirección variables, cruces distribuidos | tramos clonados, zigzag, rectas largas |
| **T2 · Redondeo** | intersecciones suaves, sin picos nuevos | esquinas vivas, rebabas, cruces en punta |
| **T3 · Composición** | partes del algoritmo presentes y conectadas | isla central, partes sueltas, algoritmo irreconocible |
| **T4 · Integración** | figura-fondo unido, color que agrupa | islas, color decorativo, celdas aisladas |
| **T5 · Cierre** | líneas de campo, fijación, estilo | cierre plano o inconcluso |
| **L1 · Alfabeto** | círculo, cuadrado, triángulo o línea con intención | formas decorativas o sin relación con el tema |
| **L2 · Estructura** | centro, jerarquía, recorrido | dispersión, falta de centro |
| **L3 · Espacio** | bordes, zonas, escala, distancia | todo en una zona, borde intacto |
| **L4 · Color** | grupos, intensidad, contraste, temperatura; también el color ausente y el compartido; monocromo declarado = `null`, no 0 | color disperso o decorativo |

## 4. Leer, no solo puntuar

Para cada criterio de lectura, sigue la secuencia de `lectura-neurografica.md`:

0. **Preguntar:** «¿Qué ves aquí? ¿Qué te llama la atención?».
1. **Observar:** «Yo veo…» (5–7 observaciones concretas).
2. **Zonas y recorrido:** «Se concentra en…; el borde… queda limpio; la mirada entra por…».
3. **Asociar:** «En el método, esto se asocia con…».
4. **Hipótesis:** «Mi lectura es que…».
5. **Confirmar:** «¿Te resuena?».
6. **Recomendar:** «Si es así, el siguiente paso es…».

La lectura no se inventa: se apoya en la evidencia visual y en el marco del método. Se escribe en `lectura_texto` del JSON y el script la imprime en la devolución.

## 5. Evidencia por criterio

Cada puntuación de T y L lleva una frase de evidencia. Sin evidencia, el criterio es `null` y se pide otra foto.

El bloque `observaciones` es la primera evidencia: sin él, la lectura no tiene prueba de visión y el script la marca como insuficiente.

| Evidencia insuficiente | Evidencia suficiente |
|---|---|
| «Muy bien redondeado.» | «Quedan 6 esquinas sin suavizar: 4 en el cuadrante inferior derecho y 2 en el borde superior.» |
| «Mucho color.» | «Dos grupos de color, azul y ocre; varios microcírculos aislados en el centro.» |
| «El círculo significa el yo.» | «El círculo central contiene el tema; el cuadrado sostiene la base; están conectados por una línea que llega al borde inferior.» |

## 6. Pasar de la observación a la puntuación

1. Lee el anclaje completo del criterio.
2. Elige el nivel que coincide con la mayor parte de la evidencia; si dudas, el más bajo.
3. Para T3 usa el anclaje del algoritmo.
4. P e I no se deducen del dibujo: salen del diálogo.
5. Registra la evidencia y deja que el script calcule bloques, total, banda y confianza.

## 7. Ejemplo de lectura

```json
{
  "modo": "imagen",
  "supuesto": "Puedo pedir lo que me corresponde, con calma y sin justificarme",
  "tecnica": {"fuente": "imagen", "T1": 3, "T2": 3, "T3": 3, "T4": 3, "T5": 2},
  "lectura": {"L1": 3, "L2": 3, "L3": 2, "L4": 3},
  "evidencias": {
    "T2": "Dos esquinas sin redondear a la izquierda; sin picos nuevos.",
    "L3": "El borde derecho queda vacío; el tema se concentra en la izquierda.",
    "L4": "Azul en la base y ocre en la figura principal; el rojo aísla el obstáculo."
  },
  "lectura_texto": "La catarsis se concentra en la izquierda y el borde derecho queda limpio: el bloqueo se vive desde el cuerpo y la historia, mientras el proyecto queda por ocupar. El azul en la base y el ocre en la figura principal muestran un recurso disponible; el rojo aislado marca el obstáculo. La lectura es que el tema pide pasar de la contención a la acción."
}
```

Devolución (extracto):

> «Lo que veo: la catarsis ocupa la izquierda y el borde derecho queda limpio. En el método, la zona izquierda se asocia con la historia y la derecha con el proyecto; la lectura es que el bloqueo está en el paso a la acción. El azul de la base y el ocre de la figura principal muestran un recurso disponible. ¿Te resuena? Si es así, la próxima hoja debería llevar la línea al borde derecho y cerrar con una acción concreta.»

## 8. Qué no hacer

- Diagnosticar trastornos o etiquetar a la persona.
- Leer un símbolo aislado como un código fijo.
- Ignorar lo que el cliente dice de su propio dibujo.
- Puntuar belleza o talento artístico.
- Inventar evidencia que no se ve.
- Convertir la lectura en una promesa de resultados.

## 9. Cuando la imagen contradice el relato

Triangula sin confrontar: «Me cuentas que redondeaste todo; en la foto veo algunas esquinas en esta zona. Es normal, son las que se esconden. ¿Las revisamos?». Puntúa lo visible y anota la discrepancia; no acuses de mentir.

## 10. Cierre

Devuelve en este orden: lectura del dibujo, cuidado y acompañamiento, escalas, tema, fortalezas, mejoras, recomendación y micro-acción. El cálculo lo hace el script; la lectura la escribes tú.

Si la foto es incompleta, la lectura es una hipótesis o el malestar desborda el dibujo, añade **qué necesita tu confirmación**: una frase concreta sobre lo que falta o lo que la persona debe validar. Si no aplica, no lo añadas. No es un descargo: es la parte del oficio que deja la última palabra a quien dibujó.

Enlaces: [lectura-neurografica.md](lectura-neurografica.md) · [rubrica.md](rubrica.md) · [evaluacion-por-autoinforme.md](evaluacion-por-autoinforme.md).
