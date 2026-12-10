# Mathesis v1.0 — Arquitectura modular, Teoría del Riesgo Colectivo (Panjer / Lundberg) y Reportes LaTeX

## Cierre integral del Roadmap aprobado
- **Arquitectura modularizada en paquetes (`nucleo/`, `ui/`, `utils.py`)**: separación limpia entre `nucleo/seguridad.py` (parser simbólico con auditoría AST previa `evaluate=False`, límites de tiempo y sanitización KaTeX sin depender de Streamlit), `nucleo/persistencia.py` (respaldo/restauración JSON segura y generador académico Markdown/$\LaTeX$) y `ui/constructores_lineal.py` (componentes reutilizables de UI e inventario), manteniendo `utils.py` como fachada 100 % retrocompatible.
- **Teoría del Riesgo Colectivo, Reaseguro y Ruina (`actuarial_motor.py`, `pages/11_Calculo_Actuarial.py`)**: **Recursión exacta de Panjer** para toda la familia $(a, b, 0)$ (Poisson, Binomial y Binomial Negativa compuesta), valuación exacta de contratos **Stop-Loss y capas XL** libre de error de truncamiento ($\mathbb{E}[(S-d)_+] = \mathbb{E}[S] - \sum_{s=0}^{d-1}(1-F_S(s))$), y **Teoría de la Ruina de Cramér–Lundberg** (coeficiente de ajuste $R$ y decaimiento exponencial $\psi(u) \le e^{-Ru}$).
- **Optimizaciones de hilo principal y memoria (`interprete_latex.py`, `calculo_conjuntos.py`, `pages/9_Calculo.py`)**: sondeo numérico previo a `sp.simplify` en `diagnosticar()`, compilación única de `sp.lambdify` en regiones topológicas con cota DNF, eliminación de `matplotlib.pyplot` en `9_Calculo.py` a favor de limpieza OO `Figure.clf()` y claves estables de ventana en `st.session_state`.
- **Exportación académica transversal (`widget_exportar_reporte`)**: descarga y vista previa de reportes en Markdown/$\LaTeX$ en Finanzas, Microeconomía, Cálculo, Probabilidad y Cálculo Actuarial.

---

# Mathesis v0.6 — Módulos de Probabilidad y Cálculo Actuarial (Vida), IPC unificado y exportación

## Nuevos módulos y capacidades (Fases 2 y 3 del Roadmap)
- **Módulo 10 — Probabilidad y Modelos de Pérdida (`probabilidad_motor.py`, `pages/10_Probabilidad.py`)**: 6 distribuciones discretas y 11 continuas/actuariales evaluadas con funciones especiales propias de doble precisión (sin dependencia obligatoria de SciPy), cuantiles exactos, **Value-at-Risk ($\operatorname{VaR}_\alpha$)** y **Tail-VaR ($\operatorname{TVaR}_\alpha$)**, normalización simbólica de densidades $c\,g(x)$, vector Normal Bivariado con exportación directa de $\Sigma$ al inventario de matrices, y simulador Monte Carlo de la Ley de los Grandes Números y Teorema Central del Límite.
- **Módulo 11 — Cálculo Actuarial I: Vida (`actuarial_motor.py`, `pages/11_Calculo_Actuarial.py`)**: Tablas regulatorias mexicanas calibradas (**CNSF EMSSA-09** y **CNSF 2000-I**, Hombres y Mujeres) y leyes de **Makeham, Gompertz y De Moivre**; funciones biométricas con identidad exacta UDD ($\mathring{e}_x = e_x + 1/2$); valores conmutados ($D_x, N_x, S_x, C_x, M_x, R_x$) con importación opcional de TEA desde `mis_inversiones`; seguros de vida discretos/continuos con segundo momento ${}^2A$ y riesgo individual $\sigma(Z)$; anualidades contingentes (incluyendo fraccionarias $m$-ésimas por Woolhouse); primas netas y comerciales con gastos ($\alpha,\beta,\gamma$); y **reservas matemáticas prospectivas $\equiv$ retrospectivas** con descomposición recursiva de Fackler (prima de riesgo, prima de ahorro y capital en riesgo).
- **Optimización IPC y Exportación Académica (`calculo_motor.py`, `pages/9_Calculo.py`, `utils.py`, `Inicio.py`)**: operación compuesta `analisis_completo_1d` (reduce 7 viajes IPC a 1 sola llamada al subproceso trabajador), descarga de desarrollos de Cálculo en Markdown/LaTeX (`.md`) y respaldo/restauración segura del inventario de sesión en `.json` reconstruido exclusivamente con `parse_seguro` (cero `eval`/`pickle`).
- **Pruebas ampliadas (`tests/test_probabilidad_actuarial.py`)**: 21 baterías automatizadas multiplataforma.

---

# Mathesis v0.5.2 — correcciones integrales, seguridad y suite multiplataforma

## Correcciones críticas respecto de v0.5.1
- **Motor de Cálculo (`calculo_motor.py`)**: restaurada la comparación simbólica `_igual(izq, der)` en límites bilaterales; corregido el bug de `sp.limit(..., dir="+-")` en $-\infty$ (`lim(2**n, n, -oo) == 0`); restaurada la partición de intervalos en huecos del dominio y asíntotas verticales en `monotonia_extremos` y `concavidad`.
- **Seguridad anti-DoS y sanitización KaTeX (`utils.py`, `interprete_latex.py`, `estructuras.py`)**: bloqueo inmediato de torres de potencias, exponentes/factoriales masivos, potencias irracionales gigantes y coeficientes binomiales astronómicos; nueva función `latex_identificador` que evita errores `KaTeX parse error: Double subscript` en nombres con múltiples guiones bajos; soporte para `A^c` sin llaves y preservación de dimensión en `complemento(Espacio(n))`.
- **Topología, lógica, gráficas, sumas y cálculo vectorial (`calculo_conjuntos.py`, `calculo_graficas.py`, `calculo_vectorial.py`, `calculo_sumas.py`, `calculo_integrales_multiples.py`, `calculo_superficies.py`, `calculo_curvas.py`)**: tratamiento canónico de bolas y esferas de radio $r=0$; rechazo de argumentos mixtos proposicionales/reales; graficación de la rama real negativa en raíces impares ($\sqrt[3]{x}$); soporte de campos nulos en 3D; detección de no conservatividad por circulación en campos vórtice cilíndricos ($\mathbb{R}^3$) y elípticos ($\mathbb{R}^2$); formato exacto de factores compuestos en productorias; eliminación de estado global mutable en integrales múltiples.
- **Módulos 1 a 9 (`pages/1_Geometria.py` – `pages/9_Calculo.py`)**: nuevo submódulo de **El Plano en $\mathbb{R}^3$** y trazas exactas en Geometría; verificaciones hermíticas/unitarias y permutación $P$ de $PA=LU$ en Matrices; corrección del cambio de base desde bases no canónicas en Transformaciones; alineación de coeficientes de Bézout en Álgebra Superior; producto interno hermítico en $\mathbb{C}^n$, Gram–Schmidt sobre conjuntos generadores L.D. y grados de libertad exactos en Rouché–Frobenius; frecuencia de cupón anualizada y detección de múltiples TIR en Finanzas; plano Traza–Determinante, manejo de equilibrios degenerados ($\det A=0$) y filtro numérico contra *casus irreducibilis* en EDOs; sliders seguros, sombreado exacto de excedentes y equilibrios de esquina en Cournot/Stackelberg/Cártel en Microeconomía.
- **Pruebas y CI (`tests/`, `.github/workflows/ci.yml`)**: suite integrada de **20 baterías** 100 % compatible con Windows, macOS y Linux (`python tests/correr_pruebas.py`), sin archivos duplicados temporales, más flujo de Integración Continua en GitHub Actions.

---

# Mathesis v0.5 — cambios respecto de v0.3

## Cálculo vectorial e integrales (Cálculo 3 y 4)
- **Integrales dobles y triples sobre regiones** (`calculo_integrales_multiples.py`): `∬_D f dA`, `∭_E f dV`, con la región como conjunto
  `{(x,y) ∣ …}`, producto de intervalos `[0,1]×[0,2]`, bola `B_r(p)` o desigualdades separadas por comas. Deduce los límites de integración
  (cartesianas con varios órdenes, **polares, cilíndricas, esféricas**, incluso con el centro trasladado), muestra el procedimiento con el jacobiano y da
  área/volumen, valor promedio y centro de masa. Cada resultado exacto se **contrasta con Monte Carlo** (SymPy a veces integra mal con raíces cuadradas).
- **Operadores**: `∇·F`, `∇×F`, `∇²f` (y `div`, `rot`, `lap`), con fórmula, términos e interpretación.
- **Campos vectoriales** (`calculo_vectorial.py`): jacobiano, divergencia, rotacional, ¿conservativo?, **función potencial** y la advertencia del
  dominio con huecos (campo del remolino: rotacional 0 pero NO conservativo, comprobado con la circulación). Figuras con líneas de flujo y curvas de nivel.
- **Integrales de línea**: `∫ f ds`, `∫ F·dr` (trabajo/circulación) y flujo plano, con comprobación por función potencial y por el teorema de Green.
- **Superficies paramétricas** (`calculo_superficies.py`): normal, plano tangente, formas fundamentales, curvaturas de Gauss y media, reconocimiento
  de plano/esfera/cilindro/cono, área, **integral de superficie y flujo**.
- **Teoremas de Green, Stokes y Gauss**: se calculan los dos lados y se comprueba que coinciden.
- **Derivación implícita** (`F(x,y)=0` → dy/dx, d²y/dx², recta tangente; `F(x,y,z)=0` → ∂z/∂x, ∂z/∂y, plano tangente) y **regla de la cadena**.

## Curvas, sumas y estructuras
- **Curvas paramétricas** (`calculo_curvas.py`): suavidad (y dónde falla), tangente, normal, binormal, curvatura, torsión, Frenet–Serret, longitud,
  evoluta, planos osculador/normal/rectificante, circunferencia osculadora; figuras 2D y 3D. «Curvatura de la gráfica» para y = f(x).
- **Sumas con subíndices** (`calculo_sumas.py`): `x_i`, `x_{i-1}`, `a_{n+1}`, `a_{ij}` son elementos de una lista; telescopado explicado, linealidad,
  reindexado, sumas dobles, evaluación con datos (x̄ = promedio) y **teorema del binomio**.
- Conjuntos, topología, lógica, cuantificadores, argumentos y congruencias (`estructuras.py`, `calculo_conjuntos.py`) e intérprete ampliado.

## Guía de uso (nueva)
- `pages/9_Calculo_Guia.py`: cómo empezar, **78 ejemplos con botón «▶ Probar»** que los carga ya escritos en el teclado, **notación de conjuntos y lógica
  explicada**, preguntas frecuentes y lo que aún no hace. Los ejemplos están en `guia_ejemplos.py` y `test_guia.py` pasa todos por la página real.
- Teclado: pestaña **ℝⁿ** (puntos, vectores, bolas, topología, conjuntos, cuantificadores) con una fila de `∬ ∭ ∇· ∇× ∇²`, plantillas de curva y
  superficie y x̄. Enlaces a la guía desde Inicio y desde la calculadora.

## Errores corregidos (varios eran resultados falsos en silencio)
- `\frac{dy}{dx}` se leía como `y/x`; `\frac{d(x²)}{dx}` como `x`. Ahora se deriva bien o se explica qué falta.
- `x_{i-1}` se leía como un símbolo `x_i1` (se perdía el signo).
- Con raíces cuadradas, SymPy daba un **0 falso** en integrales triples de bolas desplazadas: cada método exacto se valida con Monte Carlo y, si no concuerda, se descarta.
- El orden de los parámetros de una superficie (alfabético) invertía la normal (flujo −4π); ahora sigue el orden de las condiciones y se avisa la orientación.
- La **caché de la página** usaba `repr()` para curvas y superficies: dos curvas con distinto intervalo podían compartir resultado. Ahora la clave sale del contenido.
- `x!` = Γ(x+1) es válido para todo real salvo los enteros negativos (dominio, comprobaciones y gráficas).

## Pruebas
`python3 correr_pruebas.py RUTA/AL/REPO` (en `pruebas_v0_5.zip`) corre 19 baterías, incluidos 191 casos de la página y los 78 ejemplos de la guía.
Cobertura medida con ~54 expresiones típicas de Cálculo 1–4: 52 de 54 (antes 43/56). Las dos restantes: `∂²u/∂x²` con `u` sin definir (se rechaza
explicando por qué) y una suma que no tiene forma cerrada.

## Lo que aún no hace
Series de Fourier y EDP; integrales sobre uniones de regiones o regiones no acotadas; Green/Stokes/Gauss automáticos para dominios que no sean
círculo, rectángulo o bola; variable compleja; resolver recurrencias; conjuntos de ℝⁿ con n ≥ 4 (se analizan, no se dibujan).

## Notas técnicas
- `requirements.txt` no cambia (ya incluía scipy y mpmath).
- Los archivos que en tu v0.3 usaban saltos de línea CRLF conservan CRLF; el resto, LF.
