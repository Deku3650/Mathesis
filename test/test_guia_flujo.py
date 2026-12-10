import os, sys, runpy
_AQUI = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_AQUI, ".."))
for _p in (_AQUI, _REPO):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import fake_streamlit as F
import teclado_matematico as TM
from guia_ejemplos import todos_los_ejemplos

_PAG_CALCULO = os.path.join(_REPO, "pages", "9_Calculo.py")
_PAG_GUIA = os.path.join(_REPO, "pages", "9_Calculo_Guia.py")
if not os.path.exists(_PAG_CALCULO):
    _PAG_CALCULO = "9_Calculo.py"
if not os.path.exists(_PAG_GUIA):
    _PAG_GUIA = "9_Calculo_Guia.py"

def _fake_con_tabs():
    st = F.FakeSt({})
    if not hasattr(st, "tabs"):
        st.tabs = lambda nombres: [F.Ctx(st) if hasattr(F, "Ctx") else st for _ in nombres]
    for nombre in ("divider", "title"):
        if not hasattr(st, nombre):
            setattr(st, nombre, lambda *a, **k: None)
    return st

if __name__ == "__main__":
    malos = 0
    def chk(n, c, extra=""):
        global malos; malos += (not c); print(("✓ " if c else "✗ ") + n + ("" if c else f"   {extra}"))
    # 1) la página de la guía se ejecuta y ofrece un botón por ejemplo
    st = _fake_con_tabs(); sys.modules["streamlit"] = st
    botones = []
    orig = st.button
    def boton(label, **k):
        botones.append(k.get("key")); return orig(label, **k)
    st.button = boton
    try:
        runpy.run_path(_PAG_GUIA, run_name="guia")
        chk("la página de la guía se ejecuta sin errores", True)
    except Exception as e:
        import traceback; chk("la página de la guía se ejecuta sin errores", False, traceback.format_exc()[-400:])
    n = len(todos_los_ejemplos())
    chk(f"hay un botón «Probar» por cada uno de los {n} ejemplos", len([b for b in botones if b and b.startswith("ej_")]) == n, str(len(botones)))
    # 2) pulsar «Probar»: la guía deja el ejemplo en session_state y salta a la calculadora
    ej = todos_los_ejemplos()[3][1]
    st2 = _fake_con_tabs(); sys.modules["streamlit"] = st2
    st2.resp = {"ej_0_3": True}
    try:
        runpy.run_path(_PAG_GUIA, run_name="guia")
    except Exception: pass
    chk("pulsar «Probar» guarda el ejemplo en session_state", st2.session_state.get("calculo_ejemplo") == ej["latex"], str(st2.session_state))
    chk("pulsar «Probar» salta a la página de Cálculo", any(k == "switch" and "9_Calculo.py" in t for k, t in st2.log), str(st2.log[-2:]))
    # 3) la calculadora, al llegar con un ejemplo, lo carga como valor inicial del teclado (y con una clave nueva)
    st3 = F.FakeSt({}); st3.session_state["calculo_ejemplo"] = ej["latex"]; sys.modules["streamlit"] = st3
    visto = {}
    def teclado(key, **kw):
        visto.update(clave=key, valor_inicial=kw.get("valor_inicial")); return kw.get("valor_inicial") or ""
    TM.teclado_matematico = teclado
    try:
        runpy.run_path(_PAG_CALCULO, run_name="pagina")
    except F.Stop: pass
    chk("la calculadora carga el ejemplo en el teclado", visto.get("valor_inicial") == ej["latex"], str(visto))
    chk("el teclado usa una clave nueva (para que tome el valor inicial)", visto.get("clave") == "calculo_f_1", str(visto))
    chk("y calcula el ejemplo sin pulsar nada más", any(k in ("success", "markdown", "latex") for k, _ in st3.log) and not [t for k, t in st3.log if k == "error"])
    chk("el ejemplo se consume (no se recarga en la siguiente interacción)", "calculo_ejemplo" not in st3.session_state)
    print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
