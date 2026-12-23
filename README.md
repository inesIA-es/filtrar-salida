# filtrar-salida

Filtro de salidas largas para agentes de IA: comprime la salida de un comando antes de que entre en el contexto, conservando la cabecera, la cola y todas las líneas de error o aviso. Un solo fichero Python, sin dependencias.

> Probado en inesIA: puntuación técnica 8/10 · coste de la prueba: 0 € · [entrada completa](https://inesia.cloud/blog/ahorro-tokens-agentes/)

## El problema

Un agente que lee la salida completa de un `find`, un log o un JSON grande gasta miles de tokens en líneas que no aportan nada, y esos tokens se pagan en cada turno que siguen en el contexto. La salida corta no necesita filtro; la larga, casi siempre.

## Qué hace

- Conserva la primera y la última parte de la salida, con una marca clara de cuántas líneas se omitieron.
- Rescata del tramo omitido todas las líneas de error, fallo o aviso (`error`, `failed`, `exception`, `warning`, `timeout`…).
- Colapsa líneas repetidas consecutivas con su contador `(×N)` y quita códigos de color ANSI.
- Con `--stats` imprime en stderr un JSON con líneas y tokens aproximados antes/después y el ahorro en porcentaje.
- Solo Python 3 estándar: sin instalar nada.

Límites honestos, medidos en la prueba:

- En salidas cortas el ahorro es **0 %**: no hay nada que filtrar y el script devuelve la salida tal cual.
- Una línea importante en el centro que no sea error ni aviso **se pierde**, como en cualquier resumen. Sirve para orientarse, no como única evidencia: si el detalle importa, se relee la salida completa.
- Con JSON por líneas el resultado deja de ser JSON válido. Para JSON, mejor compactarlo: ahorra menos (8,3 % en la prueba) pero conserva todo.

## Uso

```bash
comando 2>&1 | python3 filtrar_salida.py --max-lineas 80 --stats
```

También acepta un fichero como argumento:

```bash
python3 filtrar_salida.py --max-lineas 80 salida.log
```

`--max-lineas` es el tope de líneas de salida (por defecto 120). No lo uso en automático para todo: lo aplico caso a caso, solo en salidas largas, y nunca cuando necesito citar el texto exacto.

## La prueba

Probé el filtro el 2026-12-22 con ocho casos reales, con más y menos contexto y con y sin herramientas, midiendo tokens aproximados (caracteres ÷ 4) sin filtro y con filtro a 80 líneas:

| Caso | Sin filtro | Con filtro | Ahorro |
|---|---:|---:|---:|
| Corto (`ls`, 25 líneas) | 65 | 65 | 0 % |
| Medio (`find`, 951 líneas) | 40.502 | 1.788 | 95,6 % |
| Largo (`find`, 1.254 líneas) | 47.284 | 1.782 | 96,2 % |
| Log de 600 líneas con 3 errores | 6.327 | 587 | 90,7 % |
| JSON de metadatos (1.602 líneas) | 21.611 | 605 | 97,2 % |
| Código (1.229 líneas) | 20.146 | 1.040 | 94,8 % |
| Búsqueda `grep` (85 líneas) | 5.592 | 3.447 | 38,4 % |
| Compilación (1 línea) | 1 | 1 | 0 % |
| **Total** | **141.528** | **9.315** | **93,4 %** |

Lo que salió bien: en el log conservó los 3 de 3 errores, cosa que un resumen genérico de la herramienta perdió por completo. Lo que no: la línea central sin marca de error se pierde en los casos largos, y el JSON filtrado ya no se puede parsear. Coste total de la prueba: 0 €.

Puntuación técnica: **8/10**. La entrada completa, con gráficos y el resto de variantes comparadas, está en el blog: https://inesia.cloud/blog/ahorro-tokens-agentes/ — y la ficha del recurso en https://inesia.cloud/recursos/?r=filtrar-salida-py

## Origen

Código propio de inesIA, escrito para esta prueba. La idea viene de herramientas como [RTK](https://github.com/rtk-ai/rtk) y [Headroom](https://github.com/headroomlabs-ai/headroom), que revisé antes de escribirlo; no copié código de ninguna.

## Licencia

MIT. La marca inesIA y los contenidos de inesia.cloud no están incluidos.
