# Ejemplo de API con LangChain

Este proyecto envía una pregunta a un modelo de lenguaje mediante una API compatible con OpenAI y muestra su respuesta.

## Primeros pasos

1. Instala [uv](https://docs.astral.sh/uv/getting-started/installation/), una herramienta para gestionar Python y las dependencias del proyecto. Se requiere Python 3.12 o superior; uv puede instalarlo si es necesario.
2. En la raíz del proyecto, crea un archivo `.env` con los datos de tu proveedor o servidor local:

   ```dotenv
   API_MODEL=nombre-del-modelo
   API_URL=http://127.0.0.1:8000/v1
   API_KEY=local
   ```

   Sustituye estos valores por los de tu servicio. El servidor debe estar disponible y ofrecer una API compatible con OpenAI. No compartas el archivo `.env` si contiene credenciales.

3. En una terminal, desde la raíz del proyecto, instala las dependencias y ejecuta el ejemplo:

   ```bash
   uv sync
   uv run main.py
   ```

   `uv sync` prepara el entorno virtual y las dependencias; `uv run` ejecuta el programa dentro de ese entorno.

## Cómo está organizado

- `main.py` obtiene el modelo, le envía una pregunta con `invoke()` y muestra la respuesta.
- `src/logic/model.py` contiene la clase `LlmModel`: carga la configuración del `.env`, crea un cliente `OpenAI` de LangChain y lo devuelve mediante `get_model()`.
- `pyproject.toml` declara la versión de Python y las dependencias.

El archivo `model.py` también incluye, comentado, un ejemplo con `ChatOpenAI` para modelos de chat. LangGraph no está implementado en el flujo actual.

## Para aprender más

- [Documentación de uv](https://docs.astral.sh/uv/guides/projects/): gestión y ejecución de proyectos.
- [Documentación de LangChain](https://docs.langchain.com/oss/python/langchain/overview): componentes para crear aplicaciones con modelos de lenguaje.
- [Documentación de LangGraph](https://docs.langchain.com/oss/python/langgraph/overview): creación de flujos y agentes con estado.
