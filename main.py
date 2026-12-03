from src.logic.model import LlmModel

def ejemplo_angchain():
    # Primero creas el objeto modelo
    modelo_base = LlmModel().get_model()

    # Envías una pregunta y muestras la respuesta generada
    respuesta = modelo_base.invoke("Explica qué es una API en una frase.")
    print(respuesta)


if __name__ == "__main__":
    ejemplo_angchain()
