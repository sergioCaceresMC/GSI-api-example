import sys

from openai import APIConnectionError, APITimeoutError

from src.logic.model import LlmModel

def ejemplo_angchain():
    # Primero creas el objeto modelo
    modelo_base = LlmModel().get_model()

    # Envías una pregunta y muestras la respuesta generada
    try:
        respuesta = modelo_base.invoke("Explica qué es una API en una frase.")
    except APITimeoutError:
        print("Error: la conexión con la API ha agotado el tiempo de espera.", file=sys.stderr)
        raise SystemExit(1)
    except APIConnectionError:
        print("Error: no se ha podido conectar con la API. Comprueba que el servidor esté disponible.", file=sys.stderr)
        raise SystemExit(1)
    print(respuesta.content)


if __name__ == "__main__":
    ejemplo_angchain()
