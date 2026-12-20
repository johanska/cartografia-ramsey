# Cartografía de Ramsey — enumeración exacta y objetivos locales

**Johan Bedoya · Catedral Research**  
Investigación independiente · Combinatoria y exploración computacional  
Versión 0.1.0 · ejemplo reproducible

Me interesa estudiar cómo cambian las restricciones de un grafo al modificar su estructura. En particular, quiero distinguir entre reducir el número de incumplimientos y reducir la magnitud de esos incumplimientos. Presento dos experimentos autocontenidos: una comprobación exhaustiva de un número de Ramsey clásico y una cartografía completa de una familia pequeña de grafos bicirculantes con dos objetivos locales.

*English abstract:* This standalone Python example verifies the classical two-color Ramsey number R(3,3)=6 by exhaustive enumeration, then maps a finite family of 512 bicirculant graphs on ten vertices. It exhibits a one-generator change that reduces the number of vertices violating a local threshold while increasing total excess. The chosen objectives are illustrative, not the original private research method.

## 1. Un control clásico: R(3,3)

Represento una coloración roja/azul del grafo completo mediante el conjunto $E$ de aristas rojas; el complemento es azul. En un conjunto de tres vértices, el triángulo es monocromático si las tres aristas son rojas o las tres son azules.

El número de Ramsey $R(3,3)=6$ es un resultado clásico que puedo demostrar de forma elemental:

- Con cinco vértices, coloreo de rojo un ciclo $C_5$ y de azul su complemento, también un ciclo de longitud cinco. No aparece ningún triángulo monocromático.
- Con seis vértices, elijo uno. Al menos tres de las cinco aristas incidentes tienen el mismo color. Si alguna arista entre esos tres vecinos tiene ese color, se forma un triángulo monocromático con el vértice elegido. En otro caso, las tres aristas entre los vecinos tienen el color opuesto y forman un triángulo de ese color.

Con ello obtengo $R(3,3)=6$. El barrido computacional comprueba este resultado conocido, de forma independiente de la demostración elemental, recorriendo las $2^{\binom n2}$ coloraciones etiquetadas.

| Vértices | Coloraciones examinadas | Sin triángulos monocromáticos | Mínimo observado |
| ---: | ---: | ---: | ---: |
| 5 | 1.024 | 12 | 0 |
| 6 | 32.768 | 0 | 2 |

Cuento coloraciones etiquetadas, no clases de isomorfismo. También incluyo el histograma del número de triángulos monocromáticos. El mínimo 2 para seis vértices aquí se verifica por enumeración exhaustiva.

## 2. Una familia bicirculante pequeña

Elijo diez vértices organizados en dos órbitas $U_i,V_i$, con $i\in\mathbb Z_5$. Una rotación común suma uno a ambos índices. Defino nueve opciones binarias de aristas rojas:

- Dos saltos internos sin orientación en $U$ (1 y 2).
- Dos saltos internos sin orientación en $V$ (1 y 2).
- Cinco desplazamientos cruzados $U_iV_{i+d}$, $d=0,\ldots,4$.

Cada opción representa un bloque de aristas. Los bloques forman una partición de las 45 aristas posibles; elegir o no cada bloque determina una coloración distinta. Por tanto, estudio $2^9=512$ patrones etiquetados con esta simetría. No pretendo enumerar todos los grafos de diez vértices ni reducir el conjunto por isomorfismos adicionales.

Dos patrones son vecinos cuando difieren en un solo generador (distancia de Hamming uno en las máscaras binarias). Esta modificación puede alterar varias aristas del grafo. El mapa local completo posee $512\cdot9/2=2304$ aristas no orientadas entre patrones.

## 3. Dos criterios que no tienen por qué concordar

Para un vértice $v$, defino $t_v$ como el número de triángulos monocromáticos que inciden en él (de cualquiera de los dos colores). Si $M$ es el número total de triángulos monocromáticos, entonces

$$
\sum_v t_v=3M.
$$

Fijo, para este ejemplo didáctico, un umbral de cinco. Defino

$$
F=\sum_v \mathbf{1}_{t_v>5},\qquad
E=\sum_v \max(0,t_v-5).
$$

$F$ es el número de vértices que incumplen el umbral; $E$ mide la suma de sus excesos. Son dos objetivos distintos que deseo minimizar. Este umbral no es una condición de Ramsey estándar ni lo presento como una medida universal.

En los 512 patrones, una sola modificación proporciona el siguiente contraejemplo a la idea de que reducir $F$ siempre reduce $E$:

| Observación | Máscara 53 | Máscara 55 |
| --- | ---: | ---: |
| Triángulos rojos | 10 | 20 |
| Triángulos azules | 10 | 5 |
| Total $M$ | 20 | 25 |
| Incidencias por vértice del grupo U | 6 | 10 |
| Incidencias por vértice del grupo V | 6 | 5 |
| Vértices fuera del límite $F$ | 10 | 5 |
| Exceso total $E$ | 10 | 25 |

El paso 53 → 55 activa el salto interno 2 del grupo U. Aunque $F$ baja a la mitad, $E$ aumenta. Las dos configuraciones son vecinas en el mapa declarado, no en un grafo de una sola arista modificada.

![Mapa de objetivos: distribución de los 512 patrones y detalle del vecino 53 a 55](resultados_demo/mapa_objetivos.png)

El frente no dominado para minimizar conjuntamente $(F,E)$ en esta familia finita contiene exactamente dos pares de objetivos: $(5,25)$ y $(10,10)$. Los alcanzan 80 y 92 patrones respectivamente. La enumeración completa permite certificar ese frente **dentro de esta familia y con este umbral**; no demuestra un óptimo entre todos los grafos de diez vértices ni para otros criterios.

## 4. Reproducción

Los cálculos y pruebas usan exclusivamente la biblioteca estándar de Python 3.

```bash
python3 ramsey.py
python3 -m unittest -v
```

El primer comando genera tres archivos en `resultados/`: `resumen.json`, `patrones.csv` y `mapa_objetivos.csv`. Incluyo los tres en `resultados_demo/` como referencias comprobables. Cada registro conserva los valores de ambos criterios, las incidencias y el número de triángulos por color. Las once pruebas contrastan, entre otras cosas, el barrido de cinco vértices frente a un contador independiente basado en conjuntos, la simetría bicirculante, el complemento, la vecindad y la no dominación.

Para regenerar **opcionalmente** el gráfico:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-visualizacion.txt
python3 visualizar.py --datos resultados --out resultados/mapa_objetivos.png
```

La imagen representa pares de objetivos, no una proyección geométrica de los grafos. Su segundo panel muestra un detalle de la zona de menor exceso. La frecuencia cuenta patrones etiquetados, no estructuras independientes.

## 5. Alcance y metodología

No he resuelto un número de Ramsey abierto. Los resultados nuevos de este repositorio se limitan a una enumeración didáctica pequeña con mis criterios explícitos. El resultado $R(3,3)=6$ y la definición de vecindad binaria son herramientas clásicas. No reproduzco las campañas originales de investigación ni incluyo sus procedimientos reservados, tampoco afirmo que el ejemplo reproduzca sus métricas.

He preparado el ejemplo con asistencia de IA, pruebas locales y controles independientes de implementación en los casos seleccionados. No cuenta con una revisión por pares ni con validación científica externa.

**Contacto:** Johan Bedoya · [secu.quan@gmail.com](mailto:secu.quan@gmail.com)

## Licencia

[MIT](LICENSE) para los archivos de este repositorio (código, documentación asociada y resultados generados del ejemplo). Esta licencia no se extiende a manuscritos, modelos, software o datos originales no incluidos, ni modifica las licencias de mis otras publicaciones.

[Más publicaciones en Zenodo](https://zenodo.org/search?q=metadata.creators.person_or_org.name%3A%22Bedoya%2C%20Johan%22&l=list&p=1&s=10&sort=bestmatch).
