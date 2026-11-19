# Neurografía refundada — Agent Skill

Skill para acompañar sesiones de neurografía y leer el dibujo. Conserva la
gramática gráfica de **Pavel Piskarev** (NeuroGraphica®) y la re-funda en la
línea de creación de la realidad de **Seth**, **Neville Goddard** y
**Florence Scovel Shinn**.

📄 **Informe de investigación:** [informe-neurografia.md](informe-neurografia.md)
— el fundamento documentado del método: historia, alfabeto, los 9 pasos, los
11 algoritmos, evidencia, crítica y límites.

## Qué hace

- **Sesión completa:** guía los 9 pasos, desde el tema y la creencia hasta la
  palabra final, con un algoritmo elegido para el tema.
- **Lectura con imagen:** observa el dibujo, lo interpreta con la gramática del
  método, puntúa 15 criterios y devuelve una lectura con recomendaciones.
- **Lectura sin imagen:** si no hay foto, guía una descripción y hace una
  lectura declarada, con la técnica estimada.

Es una **práctica de acompañamiento con efectos terapéuticos**: ordena lo
difuso, muestra lo que se evita, regula el cuerpo y devuelve agencia. No promete
un 100 % ni sustituye la atención de un trastorno grave o una urgencia.

## Qué incluye

- **9 pasos:** los 8 de Piskarev más el **Supuesto**.
- **ARL + 10 algoritmos:** NeuroLoto, NeuroÁrbol, NeuroCírculo, NeuroMandala,
  NeuroComposición, NeuroMetas, NeuroLínea de Tiempo, NeuroLluvia, NeuroRetrato
  y NeuroEspiral.
- **Rúbrica de 15 criterios en 4 bloques:** T · Ejecución 30 %, L · Lectura
  30 %, P · Proceso 20 %, I · Integración 20 %.
- **Evaluador determinista** con self-test.
- **Capa interior** de creencia, emoción, imaginación, supuesto y palabra.

## Instalación

### Claude Code

Clona el repositorio dentro de tu carpeta de skills:

```bash
git clone https://github.com/ElishaBentzi/Neurografia_Seth.git \
  ~/.claude/skills/neurografia
```

En Windows:

```powershell
git clone https://github.com/ElishaBentzi/Neurografia_Seth.git `
  "$env:USERPROFILE\.claude\skills\neurografia"
```

Claude Code lee `SKILL.md` al inicio de la conversación y carga las referencias
cuando hacen falta.

### Codex y otros agentes

Copia esta carpeta en el directorio de skills de tu agente, o indícale la ruta
a `SKILL.md`. La skill usa divulgación progresiva: `SKILL.md` es el punto de
entrada y `references/` se carga por necesidad.

### Uso manual

Abre `SKILL.md` y pásalo como instrucciones del sistema. Las referencias están
enlazadas desde ahí.

## Estructura

```
.
├── SKILL.md                  # punto de entrada
├── informe-neurografia.md    # investigación completa
├── references/               # 13 referencias de divulgación progresiva
├── assets/                   # rúbrica, esquema, plantillas y ejemplos
└── scripts/
    └── evaluar_sesion.py     # evaluador determinista con self-test
```

## Tres formas de usarla

| Modo | Cuándo | Qué hace el agente |
|---|---|---|
| **Sesión completa** | La persona quiere dibujar ahora | Encuadre, cuidado, tema/creencia/supuesto, algoritmo, guiado, cierre y lectura |
| **Lectura con imagen** | Ya dibujó y envía una foto | Observa, interpreta, puntúa T/L/P/I y devuelve la lectura |
| **Lectura sin imagen** | No hay foto | Descripción guiada, lectura declarada y confianza limitada |

Ejemplos de petición:

- *«Quiero una sesión de neurografía para un bloqueo con el trabajo.»*
- *«Ya dibujé; aquí está la foto. ¿Qué significa mi dibujo?»*
- *«No puedo enviar foto; te describo lo que hice.»*

## Evaluación

- **15 criterios, 0–4**, en cuatro bloques: T · Ejecución 30 %, L · Lectura
  30 %, P · Proceso 20 %, I · Integración 20 %.
- **Dos fuentes:** imagen con evidencia observable, o descripción con lectura
  declarada y técnica estimada.
- **Cuidado y acompañamiento:** conversación breve, nota libre y segunda opinión
  opcional. Sin listas de exclusión.
- **Bandas:** iniciación, en desarrollo, consolidado, avanzado.
- **Confianza:** media-alta, media, limitada o insuficiente.

La rúbrica es formativa y pedagógica. No es un instrumento psicométrico
validado ni convierte una lectura en un diagnóstico.

### Verificación

```bash
python scripts/evaluar_sesion.py --self-test
python scripts/evaluar_sesion.py --plantilla
```

## Alcance y evidencia

La evidencia específica del método es limitada. Los estudios directos son
pequeños y sin grupo control; la evidencia adyacente sobre arte y arteterapia es
heterogénea y tiene sus propios intereses. El informe desarrolla esa lectura con
crítica simétrica: ni la escuela ni el status quo científico son un tribunal
neutral.

Gran parte del efecto de cualquier ayuda —terapia, arte, naturaleza,
conversación, ritual— pasa por factores comunes: alianza, expectativa, ritual,
agencia, sentido y regulación del cuerpo. La neurografía los activa. Eso explica
por qué puede ayudar sin prometer resultados ni sustituir la atención de un
trastorno grave.

## Referencias

- Piskarev, P. / NeuroGraphica®. *Method* y *Glossary*:
  <https://english.neurographica.com/method/> ·
  <https://english.neurographica.com/glossary/>
- Ananyeva, E. P. (2018). *Психология и психотехника*, 2018(3), 101–112.
  DOI: [10.7256/2454-0722.2018.3.26744](https://doi.org/10.7256/2454-0722.2018.3.26744)
- Kaimal, G., Ray, K., & Muniz, J. (2016). *Art Therapy*, 33(2), 74–80.
  DOI: [10.1080/07421656.2016.1166832](https://doi.org/10.1080/07421656.2016.1166832)
- Abbing, A. et al. (2018). *PLoS ONE*, 13(12), e0208716.
  DOI: [10.1371/journal.pone.0208716](https://doi.org/10.1371/journal.pone.0208716)
- Abbing, A. et al. (2019). *PLoS ONE*, 14(12), e0225200.
  DOI: [10.1371/journal.pone.0225200](https://doi.org/10.1371/journal.pone.0225200)
- Seth (Jane Roberts). *The Nature of Personal Reality* (1974).
- Goddard, N. *Feeling Is the Secret* (1944).
- Shinn, F. S. *The Game of Life and How to Play It* (1925).

La bibliografía completa, con fechas de consulta y discusión de fuentes, está
en el [informe §19](informe-neurografia.md#19-referencias).

## Atribución

El método se atribuye a **Pavel Piskarev**; **NeuroGraphica®** es marca de sus
titulares. Esta skill es una **reconstrucción independiente**: no reproduce
materiales de curso, no certifica y no está afiliada ni avalada por el Instituto
de Psicología de la Creatividad ni por sus centros.

El paso del **Supuesto** y la capa interior son aportaciones de esta
refundación, inspiradas en Seth, Neville Goddard y Florence Scovel Shinn. No se
atribuyen a Piskarev.

## Licencia

[Creative Commons Atribución-NoComercial-CompartirIgual 4.0 Internacional](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Puedes compartir y adaptar con atribución, sin fines comerciales y bajo la
misma licencia. El texto completo está en [LICENSE](LICENSE).
