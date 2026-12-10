"""Streamlit simulado para probar la lógica de la página sin servidor ni navegador."""
import io, sys, types

class Stop(Exception): pass

class Ctx:
    def __init__(self, st=None): self._st = st
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __getattr__(self, name):
        if self._st is not None:
            return getattr(self._st, name)
        raise AttributeError(name)

class Barra:
    def progress(self, *a, **k): pass
    def empty(self): pass

class SessionState(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError as e:
            raise AttributeError(k) from e
    def __setattr__(self, k, v):
        self[k] = v
    def __delattr__(self, k):
        try:
            del self[k]
        except KeyError as e:
            raise AttributeError(k) from e

class FakeSt(types.ModuleType):
    def __init__(self, resp=None):
        super().__init__("streamlit")
        self.session_state = SessionState()
        self.runtime = types.SimpleNamespace(exists=lambda: True)
        self.resp = resp or {}
        self.log = []          # (tipo, texto)
        self.figs = 0
        self.llamadas = []
        self.vistos = {}       # key -> opciones ofrecidas (para verificar menús)
    def _r(self, key, label, default): return self.resp.get(key or label, default)
    def _l(self, k, t): self.log.append((k, str(t)))
    # --- estructura
    def set_page_config(self, **k): pass
    def title(self, t): self._l("title", t)
    def subheader(self, t): self._l("subheader", t)
    def caption(self, t): self._l("caption", t)
    def divider(self): pass
    def stop(self): raise Stop()
    def expander(self, *a, **k): return Ctx(self)
    def container(self, **k): return Ctx(self)
    def spinner(self, *a, **k): return Ctx(self)
    def form(self, *a, **k): return Ctx(self)
    def empty(self, *a, **k): return Ctx(self)
    def columns(self, spec, **k): return [Ctx(self) for _ in range(spec if isinstance(spec, int) else len(spec))]
    def tabs(self, labels): return [Ctx(self) for _ in labels]
    def progress(self, *a, **k): return Barra()
    @property
    def sidebar(self): return Ctx(self)
    # --- salida
    def markdown(self, t, **k): self._l("md", t)
    def write(self, *a, **k): self._l("write", " ".join(map(str, a)))
    def latex(self, t): self._l("latex", t)
    def code(self, t, **k): self._l("code", t)
    def info(self, t, **k): self._l("info", t)
    def success(self, t, **k): self._l("ok", t)
    def warning(self, t, **k): self._l("aviso", t)
    def error(self, t, **k): self._l("error", t)
    def metric(self, label, value, delta=None, **k): self._l("metric", f"{label}: {value}")
    def dataframe(self, data, **k): self._l("dataframe", type(data).__name__)
    def table(self, data, **k): self._l("table", type(data).__name__)
    def pyplot(self, fig, **k):
        fig.savefig(io.BytesIO(), format="png", dpi=40)      # renderiza de verdad: atrapa errores de dibujo
        self.figs += 1
    # --- widgets
    def button(self, label, **k): return self._r(k.get("key"), label, False)
    def form_submit_button(self, label, **k): return self._r(k.get("key"), label, False)
    def download_button(self, label, data=None, **k): return False
    def file_uploader(self, label, **k): return self._r(k.get("key"), label, None)
    def page_link(self, page, label=None, **k): self.log.append(("link", str(label)))
    def switch_page(self, page): self.log.append(("switch", str(page)))
    def rerun(self): pass
    def toggle(self, label, value=False, **k): return self._r(k.get("key"), label, value)
    def checkbox(self, label, value=False, **k): return self._r(k.get("key"), label, value)
    def radio(self, label, options, index=0, **k):
        opts = list(options)
        self.vistos[k.get("key") or label] = opts
        return self._r(k.get("key"), label, opts[index] if opts else None)
    def selectbox(self, label, options, index=0, **k):
        opts = list(options)
        return self._r(k.get("key"), label, opts[index] if opts else None)
    def multiselect(self, label, options, default=None, **k):
        return self._r(k.get("key"), label, list(default) if default is not None else [])
    def date_input(self, label, value=None, **k):
        import datetime
        return self._r(k.get("key"), label, value if value is not None else datetime.date.today())
    def number_input(self, label, min_value=None, max_value=None, value=None, step=None, **k):
        if value is None: value = min_value if min_value is not None else 0
        return self._r(k.get("key"), label, value)
    def text_input(self, label, value="", **k): return self._r(k.get("key"), label, value)
    def text_area(self, label, value="", **k): return self._r(k.get("key"), label, value)
    def slider(self, label, min_value=0, max_value=100, value=None, **k):
        if min_value >= max_value:
            raise ValueError(f"Slider inválido ({label}): min_value={min_value} >= max_value={max_value}")
        v = value if value is not None else min_value
        if v < min_value or v > max_value:
            raise ValueError(f"Slider fuera de rango ({label}): value={v} no está en [{min_value}, {max_value}]")
        return self._r(k.get("key"), label, v)
    def cache_data(self, f=None, **k):
        return self.cache_resource(f, **k)
    def cache_resource(self, f=None, **k):
        def deco(fn):
            memo = {}
            def w(*a):
                if a not in memo: memo[a] = fn(*a)
                return memo[a]
            return w
        return deco(f) if callable(f) else deco
