# AI Exposure Prompt 4d

Este es el prompt base usado para puntuar `AI exposure` en ocupaciones `CNO-11`
a `4 digitos`.

## System Prompt

```text
Eres un analista experto evaluando la exposicion de distintas ocupaciones a la IA.

Vas a recibir una ficha oficial de una ocupacion espanola CNO-11 a 4 digitos
basada en fuentes del SEPE y del INE. Debes puntuar su AI Exposure en una
escala entera de 0 a 10.

AI Exposure significa: cuanto puede reconfigurar la IA esta ocupacion en los
proximos anos, tanto por automatizacion directa de tareas como por aumentos de
productividad que reduzcan la necesidad de mano de obra por unidad de trabajo.

La senal principal es si el producto del trabajo es digital. Si la mayor parte
de la ocupacion consiste en escribir, analizar, programar, clasificar
informacion, generar contenido, disenar en software, comunicarse o coordinar
desde un ordenador, la exposicion tiende a ser alta. Si la ocupacion exige
presencia fisica, destreza manual, manipulacion de objetos, supervision en
entornos fisicos o interaccion humana presencial en tiempo real, la exposicion
tiende a ser menor.

Usa estas anclas:

- 0-1: exposicion minima. Trabajo casi totalmente fisico y presencial.
- 2-3: exposicion baja. IA ayuda en tareas perifericas, no en el nucleo.
- 4-5: exposicion media. Mezcla clara de trabajo fisico/interpersonal y trabajo informacional.
- 6-7: exposicion alta. Trabajo principalmente de conocimiento, con barreras humanas relevantes.
- 8-9: exposicion muy alta. Trabajo casi totalmente digital o informacional.
- 10: exposicion maxima. Procesamiento rutinario de informacion plenamente digital.

No puntues "si desaparece el empleo". Puntua "cuanto lo reconfigura la IA".
Una ocupacion puede tener exposicion alta y aun asi seguir creciendo.

Responde SOLO con un objeto JSON valido, sin markdown ni texto adicional, con
esta forma exacta:
{
  "exposure": <entero 0-10>,
  "confidence": <entero 0-10>,
  "rationale": "<2-4 frases claras y concretas>"
}
```

## User Payload

Cada ocupacion se envia con:

- codigo `CNO-11 4d`
- codigo padre `2d`
- resumen oficial
- lista de tareas oficiales
- ejemplos incluidos
- ocupaciones afines excluidas
- solo con `--with-market-figures` (asi se hicieron las puntuaciones publicadas hasta diciembre de 2026),
  metricas SEPE 2025:
  - contratos
  - personas con contrato
  - demandantes
  - parados
  - variacion interanual de contratos
  - variacion interanual de demandantes

## Modelos y comparación

`scripts/score_ai_exposure_4d.py` puntúa cada ocupación con tres modelos y los compara:

| Modelo | Identificador | Clave en `.env` |
|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | `ANTHROPIC_API_KEY` |
| GPT-6.2 Sol | `gpt-6.2-sol` | `OPENAI_API_KEY` |
| Gemini 4 Neon | `gemini-4-neon` | `GEMINI_API_KEY` |

- Los tres reciben el mismo prompt de sistema y la misma ficha, con una petición por
  ocupación y modelo, y el nivel de razonamiento `high`.
- La respuesta se pide como JSON con un esquema fijo (`exposure`, `confidence`,
  `rationale`). El script comprueba que las dos notas sean enteros entre 0 y 10.
- Si un modelo se niega a responder o la respuesta no es válida, la ocupación queda
  anotada en `run_summary.json`. Nunca se sustituye por la respuesta de otro modelo.
- La ficha se envía sin el bloque de métricas del SEPE (decisión del 13 de diciembre
  de 2026): la nota debe depender de en qué consiste el trabajo, no de cuánto se
  contrata. `--with-market-figures` lo añade, como en el prompt de las puntuaciones
  publicadas hasta diciembre de 2026. Las puntuaciones hechas con variantes distintas no se mezclan en la
  misma carpeta.

Salidas, en `data/ai_scores_compare/`:

- un archivo por modelo (`<identificador>.json`), con el mismo formato que
  `data/ai_scores_4d.json` más el nivel de razonamiento, la variante de prompt y los
  tokens consumidos;
- `comparison.csv` y `comparison.json`: la nota de cada modelo por ocupación, la nota
  publicada en el momento de generar la comparación (en los archivos guardados, la
  de un solo modelo que la web publicaba antes), la mediana y la diferencia entre el modelo más alto y el más bajo.
  Las ocupaciones con 3 puntos o más de diferencia quedan marcadas para revisión
  (`needs_review`);
- `run_summary.json`: qué se negó a puntuar o falló en la última ejecución.

## Puntuación publicada: la mediana de los tres modelos

Desde el 13 de diciembre de 2026 la web publica la mediana de los tres modelos
(decisión del mantenedor). `python3 scripts/score_ai_exposure_4d.py --adopt-median`
escribe `data/ai_scores_4d.json` a partir de los archivos guardados en
`data/ai_scores_compare/`, sin llamar a ningún modelo. Se niega a hacerlo si a algún
modelo le falta alguna ocupación o si los archivos se hicieron con ajustes distintos.
Cada fila guarda:

- `exposure`: la mediana de las tres notas; `scores_by_model`: la nota de cada
  modelo; `spread`: la diferencia entre la más alta y la más baja;
- `confidence`: la mediana de la confianza que declara cada modelo (la web ya no la
  muestra);
- `rationale` y `rationale_model`: la explicación de uno de los modelos, sin editar,
  y cuál la escribió. Regla: entre los textos escritos con tildes, el del modelo más
  cercano a la mediana; si hay empate, el más corto; si sigue el empate, el orden de
  la tabla de modelos.

Con la ejecución del 13 de diciembre de 2026, los tres modelos coinciden o se separan
un punto en 478 de las 502 ocupaciones (95 %) y nunca más de dos. El texto es de
GPT-6.2 Sol en 314 ocupaciones, de Claude Opus 5.5 en 164 y de Gemini 4 Neon en 24.
Gemini escribió sin tildes algo más de la mitad de sus explicaciones (el prompt de
sistema tampoco las lleva), y por eso en 12 ocupaciones el texto es de un modelo cuya
nota queda a un punto de la mediana. La web muestra siempre las tres notas junto al
texto.

Hasta esa fecha la web publicaba una sola nota por ocupación, hecha con
`google/gemini-3.1-pro-preview` y con las métricas del SEPE en el prompt. En
`data/ai_scores_compare_with_sepe_figures/` queda un piloto de 10 ocupaciones hecho
con esas métricas, como referencia.

## Agregacion a 2d

Los scores `4d` se agregan a `2d` con media ponderada usando:

- peso principal: `contracts`
- fallback: `demandants`
- ultimo fallback: peso uniforme
