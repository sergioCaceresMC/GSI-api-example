import argparse
import os
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prueba los modelos definidos en API_MODELS dentro de .env.example."
    )
    parser.parse_args()

    raiz = Path(__file__).resolve().parent
    lista = dotenv_values(raiz / ".env.example").get("API_MODELS") or ""
    modelos = [modelo for modelo in map(str.strip, lista.split(",")) if modelo]
    if not modelos:
        print("Define API_MODELS en .env.example con una lista separada por comas.", file=sys.stderr)
        return 2

    fallidos = []

    for modelo in modelos:
        print(f"\n=== {modelo} ===", flush=True)
        resultado = subprocess.run(
            [sys.executable, str(raiz / "main.py")],
            cwd=raiz,
            env={**os.environ, "API_MODEL": modelo},
            check=False,
        )
        if resultado.returncode:
            fallidos.append(modelo)
            print(f"Fallo (código {resultado.returncode})", file=sys.stderr, flush=True)
        else:
            print("Consulta completada", flush=True)

    print(f"\nConsultas completadas: {len(modelos) - len(fallidos)}/{len(modelos)}")
    if fallidos:
        print(f"Modelos con fallos: {', '.join(fallidos)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
