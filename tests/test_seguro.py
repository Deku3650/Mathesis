import os, sys, time, sympy as sp
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import calculo_motor as M
from interprete_latex import ascii_a_sympy as P

def bloques_txt(r): return " ".join(str(b[1]) for b in r["bloques"] if b[0] != "tabla")
if __name__ == "__main__":
    x = sp.Symbol("x", real=True); malos = 0
    def chk(n, c, extra=""):
        global malos; malos += (not c); print(("✓ " if c else "✗ ")+n+("" if c else f"  {extra}"))
    t0=time.time(); M.precalentar(); print(f"precalentado en {time.time()-t0:.1f}s (arranque de SymPy en el trabajador)")
    t0=time.time(); r = M.ejecutar_seguro("limite_1d", P("sin(x)/x"), x, sp.Integer(0), "+-"); t1=time.time()-t0
    chk(f"operación normal en proceso aparte ({t1:.2f}s)", any("vale" in str(b[1]) for b in r["bloques"]) and r["datos"].get("existe"), bloques_txt(r)[:100])
    t0=time.time(); r2 = M.ejecutar_seguro("limite_1d", P("sin(x)/x"), x, sp.Integer(0), "+-"); t2=time.time()-t0
    chk(f"segunda llamada rápida ({t2:.2f}s)", t2 < 3.0)
    pid_a = M.ejecutar_seguro("_autotest")["datos"]["pid"]
    import os; chk("corre en OTRO proceso", pid_a != os.getpid())
    t0=time.time(); r = M.ejecutar_seguro("_autotest", colgar=True, timeout=3); dt=time.time()-t0
    chk(f"bucle infinito: se corta a los ~3 s (tardó {dt:.1f}s)", r["datos"].get("timeout") and 2.5 < dt < 8, str(r))
    print("     aviso:", bloques_txt(r)[:110])
    t0=time.time(); r = M.ejecutar_seguro("_autotest", segundos=1); dt=time.time()-t0
    chk(f"tras matar un trabajador, el siguiente funciona ({dt:.1f}s)", r["bloques"][0][0]=="ok", str(r))
    if sys.platform != "win32":
        r = M.ejecutar_seguro("_autotest", memoria_mb=6000, timeout=15)
        chk("agotar memoria: la app NO se cae y avisa", any(b[0] in ("error","aviso") for b in r["bloques"]), str(r)); print("     aviso:", bloques_txt(r)[:140])
        r = M.ejecutar_seguro("_autotest", segundos=1)
        chk("tras agotar memoria, sigue funcionando", r["bloques"][0][0]=="ok", str(r))
    else:
        print("ℹ agotar memoria (RLIMIT_AS): omitido en Windows (exclusivo de POSIX)")
    r = M.ejecutar_seguro("operacion_que_no_existe"); chk("operación desconocida → error claro", r["bloques"][0][0]=="error")
    # un cálculo realmente pesado de SymPy
    t0=time.time(); r = M.ejecutar_seguro("limite_1d", P("(1+1/x)^(x^x)"), x, sp.oo, "+-", timeout=6); dt=time.time()-t0
    chk(f"cálculo pesado real de SymPy: no bloquea ({dt:.1f}s)", dt < 12); print("     →", bloques_txt(r)[:100])
    # concurrencia: 3 hilos a la vez con 1 trabajador (se encolan)
    import threading; salidas=[]
    def hilo(): salidas.append(M.ejecutar_seguro("_autotest", segundos=1)["bloques"][0][0])
    t0=time.time(); hs=[threading.Thread(target=hilo) for _ in range(3)]; [h.start() for h in hs]; [h.join() for h in hs]
    chk(f"3 usuarios simultáneos se atienden en cola ({time.time()-t0:.1f}s)", salidas==["ok"]*3, str(salidas))
    M.cerrar_trabajadores()
    print("\nRESULTADO:", "TODO OK" if not malos else f"{malos} problema(s)")
