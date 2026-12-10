# 🏛️ MATHESIS V1.0 — Plataforma Interactiva de Ciencias Actuariales y Matemáticas

**MATHESIS** es un entorno web de cómputo simbólico, numérico y visualización geométrica desarrollado para estudiantes y docentes de la licenciatura en **Actuaría** y carreras afines (**Facultad de Ciencias, UNAM**).

Combina **SymPy**, **NumPy**, **SciPy**, **Matplotlib** y un **teclado matemático interactivo basado en MathLive** dentro de **Streamlit**, permitiendo escribir notación matemática natural ($\LaTeX$), recibir diagnósticos pedagógicos en español y compartir objetos matemáticos entre módulos mediante memoria de sesión.

---

## 📚 Módulos incluidos

| Módulo | Archivo | Contenido principal |
|---|---|---|
| **Inicio e Inventario** | `Inicio.py` | Resumen de memoria compartida (vectores, matrices, transformaciones, complejos e inversiones), respaldo/restauración en `.json` y navegación a los 11 módulos. |
| **1. Geometría Analítica** | `pages/1_Geometria.py` | Rectas y triángulos (recta de Euler), planos en $\mathbb{R}^3$, cónicas canónicas y con rotación ($Bxy$), superficies cuádricas y coordenadas polares/cilíndricas/esféricas. |
| **2. Álgebra Matricial** | `pages/2_Matrices.py` | Operaciones exactas, Gauss-Jordan paso a paso, factorizaciones ($PA=LU$, $QR$, Cholesky, SVD, pseudoinversa), formas cuadráticas y matriz Hessiana. |
| **3. Transformaciones Lineales** | `pages/3_Transformaciones.py` | Núcleo, imagen, nulidad, rango, cambio de base general $P^{-1}AQ$, composición, visualización en $\mathbb{R}^2$ y teorema de Cayley–Hamilton. |
| **4. Álgebra Superior** | `pages/4_Algebra_Superior.py` | Conjuntos, combinatoria, teorema del binomio, algoritmo extendido de Euclides (Bézout), números complejos (raíces de De Moivre) y polinomios en $\mathbb{C}[x]$. |
| **5. Vectores y Sistemas** | `pages/5_Vectores_Ecuaciones.py` | Espacios vectoriales en $\mathbb{R}^n/\mathbb{C}^n$, ortonormalización de Gram–Schmidt, proyección ortogonal y sistemas lineales vía Rouché–Frobenius. |
| **6. Matemáticas Financieras** | `pages/6_Matematicas_Financieras.py` | Interés simple/compuesto/continuo, fuerza de interés $\delta(t)$, tasas equivalentes, conteo de días (`Actual/365 Fixed`, `Actual/360`, `30/360 US`), anualidades, amortización, bonos (duración de Macaulay/modificada, convexidad) y VPN/TIR múltiple. |
| **7. Ecuaciones Diferenciales** | `pages/7_Ecuaciones_Diferenciales.py` | Sistemas lineales $\dot{x}=Ax$ en $\mathbb{R}^2/\mathbb{R}^3$ (diagonalización, complejificación, forma de Jordan, plano traza–determinante), EDOs de 1.º y 2.º orden y transformada de Laplace. |
| **8. Microeconomía** | `pages/8_Economia_microeconomia.py` | Equilibrio de Marshall, impuestos/subsidios/controles de precios, consumidor y ecuación de Slutsky, isocuantas/isocostos, costos de corto plazo y monopolio/duopolio (Cournot, Stackelberg, cártel). |
| **9. Cálculo I–IV y Guía** | `pages/9_Calculo.py`, `pages/9_Calculo_Guia.py` | Teclado matemático con intérprete propio (sin `eval`), análisis 1D unificado en una sola llamada IPC, series, Taylor, topología y lógica en $\mathbb{R}^n$, curvas (Frenet–Serret), superficies, integrales múltiples con validación Monte Carlo, teoremas de Green/Stokes/Gauss, exportación a Markdown/LaTeX + 78 ejemplos interactivos. |
| **10. Probabilidad I y II** | `pages/10_Probabilidad.py`, `probabilidad_motor.py` | 6 distribuciones discretas y 11 continuas/de severidad actuarial, medidas de riesgo de cola ($\operatorname{VaR}_\alpha$ y $\operatorname{TVaR}_\alpha$), normalización simbólica de densidades, normal bivariada (exportando $\Sigma$ al inventario) y simulador Monte Carlo (LGN y TCL). |
| **11. Cálculo Actuarial (Vida y Riesgo)** | `pages/11_Calculo_Actuarial.py`, `actuarial_motor.py` | Tablas regulatorias mexicanas (CNSF EMSSA-09 y CNSF 2000-I) y leyes de Makeham/Gompertz/De Moivre, conmutados ($D_x, N_x, S_x, C_x, M_x, R_x$), seguros con varianza individual, anualidades (Woolhouse), primas netas/comerciales, reservas prospectivas $\equiv$ retrospectivas (Fackler), **Recursión de Panjer**, **Reaseguro Stop-Loss/XL** y **Teoría de la Ruina de Cramér–Lundberg**. |

---

## 🚀 Instalación y ejecución local

Requiere **Python 3.11+** (compatible con Windows, Linux y macOS).

```bash
pip install -r requirements.txt
streamlit run Inicio.py
```

---

## 🧪 Ejecución de la suite de pruebas

El repositorio incluye **21 baterías automatizadas** en `tests/` (intérprete $\LaTeX$, motor aislado con límites de tiempo, estructuras topológicas y lógicas, cálculo vectorial, integrales múltiples, regresiones V0.5.2, probabilidad y cálculo actuarial V0.6, simulación completa de UI con `fake_streamlit.py` y los 78 ejemplos de la guía):

```bash
# Suite completa (21 baterías)
python tests/correr_pruebas.py

# Modo rápido (omite simulación exhaustiva de página y guía)
python tests/correr_pruebas.py rapido
```

---

## 🛡️ Arquitectura de seguridad y estabilidad

- **Cero `eval()`**: Tanto `interprete_latex.py` como `utils.parse_seguro()` construyen expresiones simbólicas con gramáticas y guardas explícitas contra ataques de denegación de servicio algebraico (torres de potencias, factoriales masivos y conversión de enteros gigantes).
- **Aislamiento en subprocesos (`calculo_motor.py`)**: Las operaciones pesadas de Cálculo se ejecutan en un proceso trabajador independiente con *timeout* duro y recuperación automática ante bloqueos.
- **Gestión segura de memoria gráfica**: Todas las figuras de Matplotlib se cierran explícitamente tras renderizarse para evitar fugas de RAM en despliegues multiusuario.
