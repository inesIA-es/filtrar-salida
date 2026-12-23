#!/usr/bin/env python3
"""Filtro propio de inesIA para salidas largas de herramientas.

Idea adaptada (sin copiar código) de RTK/Headroom/Context Mode, verificados
2026-12-22: comprimir la salida de comandos antes de meterla en contexto.
Uso:  comando 2>&1 | filtrar_salida.py [--max-lineas N] [--stats]
Conserva: cabecera, cola, y TODAS las líneas de error/aviso/fallo.
Deduplica líneas repetidas consecutivas y quita códigos ANSI.
Nunca usar como única evidencia en trabajo delicado: si el detalle importa,
releer la salida completa o el archivo original.
"""
import argparse, json, re, sys

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
CLAVE = re.compile(r"(?i)\b(error|fail|failed|failure|exception|traceback|warn|warning|denied|refused|timeout|fatal|panic|not found|no such|invalid|❌|⚠)\b")

def filtrar(texto: str, max_lineas: int = 120) -> tuple[str, dict]:
    lineas = [ANSI.sub("", l).rstrip() for l in texto.splitlines()]
    total = len(lineas)
    # dedupe consecutivas
    dedup, repetidas = [], 0
    for l in lineas:
        if dedup and l == dedup[-1][0]:
            dedup[-1][1] += 1; repetidas += 1
        else:
            dedup.append([l, 1])
    planas = [l if n == 1 else f"{l}  (×{n})" for l, n in dedup]
    if len(planas) <= max_lineas:
        salida = planas
    else:
        cabeza, cola = max_lineas // 3, max_lineas // 3
        claves = [l for l in planas[cabeza:-cola] if CLAVE.search(l)]
        hueco = max_lineas - cabeza - cola - len(claves)
        omitidas = len(planas) - cabeza - cola - len(claves)
        marca = [f"[… {omitidas} líneas omitidas por filtrar_salida.py; "
                 f"{len(claves)} líneas de error/aviso conservadas …]"]
        salida = planas[:cabeza] + marca + claves[:max(0, hueco + len(claves))] + planas[-cola:]
    texto_salida = "\n".join(salida) + ("\n" if salida else "")
    stats = {
        "lineas_antes": total, "lineas_despues": len(salida),
        "caracteres_antes": len(texto), "caracteres_despues": len(texto_salida),
        "tokens_aprox_antes": len(texto) // 4, "tokens_aprox_despues": len(texto_salida) // 4,
        "ahorro_pct": round(100 * (1 - len(texto_salida) / len(texto)), 1) if texto else 0.0,
        "repetidas_colapsadas": repetidas,
        "errores_conservados": sum(1 for l in salida if CLAVE.search(l)),
    }
    return texto_salida, stats

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--max-lineas", type=int, default=120)
    p.add_argument("--stats", action="store_true", help="estadísticas JSON a stderr")
    p.add_argument("archivo", nargs="?", help="archivo; por defecto stdin")
    a = p.parse_args()
    texto = open(a.archivo, encoding="utf-8", errors="replace").read() if a.archivo else sys.stdin.read()
    salida, stats = filtrar(texto, a.max_lineas)
    sys.stdout.write(salida)
    if a.stats:
        print(json.dumps(stats, ensure_ascii=False), file=sys.stderr)
