# API de modelos de GSI con LiteLLM y Ollama

[English](README.en.md)

Usa Postman o un cliente HTTP similar para consultar el catálogo, enviar mensajes o gestionar modelos Ollama. La misma clave Bearer da acceso a todas estas operaciones.

## Índice

- [1. Cliente Python con LangChain](#1-cliente-python-con-langchain)
  - [1.1. Ejecutar el cliente desde la terminal](#11-ejecutar-el-cliente-desde-la-terminal)
  - [1.2. Probar varios modelos automáticamente](#12-probar-varios-modelos-automáticamente)
- [2. Configurar Postman](#2-configurar-postman)
- [3. Elegir el servidor de inferencia](#3-elegir-el-servidor-de-inferencia)
  - [3.1. Usar Ollama en Agua o Nieve](#31-usar-ollama-en-agua-o-nieve)
  - [3.2. Usar vLLM](#32-usar-vllm)
- [4. Arquitectura del servidor](#4-arquitectura-del-servidor)
- [5. Consultar y gestionar modelos](#5-consultar-y-gestionar-modelos)
  - [5.1. Qué identificador usar en `model`](#51-qué-identificador-usar-en-model)
  - [5.2. Consultar el catálogo general](#52-consultar-el-catálogo-general)
  - [5.3. Consultar el catálogo de una instancia](#53-consultar-el-catálogo-de-una-instancia)
  - [5.4. Chatear por la ruta general](#54-chatear-por-la-ruta-general)
  - [5.5. Chatear con un Ollama concreto](#55-chatear-con-un-ollama-concreto)
  - [5.6. Operaciones de gestión](#56-operaciones-de-gestión)
    - [5.6.1. Listar modelos instalados](#561-listar-modelos-instalados)
    - [5.6.2. Listar modelos cargados en memoria](#562-listar-modelos-cargados-en-memoria)
    - [5.6.3. Consultar los detalles de un modelo](#563-consultar-los-detalles-de-un-modelo)
    - [5.6.4. Descargar un modelo](#564-descargar-un-modelo)
    - [5.6.5. Precargar un modelo](#565-precargar-un-modelo)
    - [5.6.6. Generar texto](#566-generar-texto)
    - [5.6.7. Liberar memoria](#567-liberar-memoria)
    - [5.6.8. Copiar un modelo](#568-copiar-un-modelo)
    - [5.6.9. Eliminar un modelo](#569-eliminar-un-modelo)

## 1. Cliente Python con LangChain

### 1.1. Ejecutar el cliente desde la terminal

Necesitas Python 3.12 o superior y [uv](https://docs.astral.sh/uv/getting-started/installation/). Si aún no tienes un `.env`, créalo desde la plantilla en la raíz del proyecto.

```powershell
Copy-Item .env.example .env
```

En `.env`, sustituye `API_MODEL` por un identificador de GSI y `API_KEY` por tu clave de inferencia. Para Ollama, la configuración tendrá la forma `API_MODEL=ollama_chat/llama3.2:1b`. `API_URL` acepta tanto `https://vllm-aire.gsi.upm.es/v1/chat/completions` como la base `https://vllm-aire.gsi.upm.es/v1`. Guarda la clave solo en tu entorno o en el archivo `.env`, que Git ignora. Para elegir Agua o Nieve, usa la base de la tabla [Usar Ollama en Agua o Nieve](#31-usar-ollama-en-agua-o-nieve) y escribe en `API_MODEL` el nombre nativo que devuelve el catálogo de esa instancia. Por ejemplo, para Nieve, si tiene instalado el modelo:

```dotenv
API_URL=https://vllm-aire.gsi.upm.es/ollama/ollama2/v1
API_MODEL=qwen2.5:0.5b
API_KEY=tu-clave-de-inferencia
```

```powershell
uv sync
uv run main.py
```

### 1.2. Probar varios modelos automáticamente

Edita `API_MODELS` directamente en [`.env.example`](.env.example). Escribe los identificadores separados por comas. Si `API_URL` usa la base general `/v1`, conserva el prefijo `ollama_chat/` de cada modelo de Ollama. Si apunta a una instancia concreta, usa los nombres nativos de esa instancia.

```dotenv
API_MODELS=ollama_chat/llama3.2:1b,ollama_chat/qwen2.5:0.5b
```

Para una instancia concreta, la misma lista sería `API_MODELS=llama3.2:1b,qwen2.5:0.5b` si ambos modelos están instalados allí. Ejecuta el script desde la raíz del proyecto.

```powershell
uv run probar_modelos.py
```

El script lee la lista de `.env.example` cada vez que se ejecuta. Lanza `main.py` con la misma pregunta y un `API_MODEL` distinto por ejecución. La URL y la clave siguen saliendo de `.env` o del entorno. Si falla un modelo, continúa con el siguiente y muestra un resumen. Devuelve `0` si todas las consultas se completan, `1` si alguna falla o `2` si la lista está vacía o falta.

## 2. Configurar Postman

1. Crea una petición y selecciona el método y la URL de la operación. La URL base de GSI es `https://vllm-aire.gsi.upm.es`.
2. En **Authorization**, selecciona **Bearer Token** y pega la clave de GSI en **Token**. Postman añade el prefijo `Bearer`. [Autenticación Bearer en Postman](https://learning.postman.com/docs/use/send-requests/authorization/authorization-types)
3. Si la petición lleva JSON, elige **Body → raw → JSON** y pega el cuerpo del ejemplo. Para un `GET`, deja el cuerpo vacío. Pulsa **Send**. [Cuerpos JSON en Postman](https://learning.postman.com/docs/use/send-requests/create-requests/parameters/)

Puedes guardar la URL base como variable `base_url` y la clave en Postman Vault. Los ejemplos usan `{{base_url}}` sin una barra final.

## 3. Elegir el servidor de inferencia

Usa la clave de inferencia del gateway de Agua para acceder a Ollama o vLLM. En Ollama, la ruta selecciona la instancia. En vLLM, el alias de `model` selecciona el destino dentro de la ruta general.

### 3.1. Usar Ollama en Agua o Nieve

La ruta de Nieve está disponible cuando el gateway de Agua tiene desplegado el YAML con `ollama2`. [Configuración del gateway](../litellm-gateway/config.yaml)

| Equipo | Alias | Base `API_URL` del cliente | Catálogo en Postman |
|---|---|---|---|
| Agua | `ollama1` | `https://vllm-aire.gsi.upm.es/ollama/ollama1/v1` | `GET {{base_url}}/ollama/ollama1/v1/models` |
| Nieve | `ollama2` | `https://vllm-aire.gsi.upm.es/ollama/ollama2/v1` | `GET {{base_url}}/ollama/ollama2/v1/models` |

### 3.2. Usar vLLM

Consulta `GET https://vllm-aire.gsi.upm.es/v1/models` y elige uno de los alias de vLLM que aparecen en `data[].id`. El YAML del gateway configura `gsi-vllm-model1` y `gsi-vllm-model2`. Envía el alias como `model` a `POST /v1/chat/completions` con la clave de inferencia del gateway de Agua. [Alias configurados](../litellm-gateway/config.yaml)

Para ejecutar `uv run main.py` con vLLM, configura el archivo `.env` así:

```dotenv
API_URL=https://vllm-aire.gsi.upm.es/v1
API_MODEL=gsi-vllm-model1
API_KEY=tu-clave-de-inferencia
```

## 4. Arquitectura del servidor

El cliente entra por HTTPS en `vllm-aire.gsi.upm.es`. El gateway de Agua valida la clave Bearer y enruta la petición según la URL y, para el chat general, según el identificador de modelo.

```mermaid
flowchart LR
    Client["Cliente · Python, curl, PowerShell o Postman"]
    HTTPS["Entrada HTTPS<br/>vllm-aire.gsi.upm.es"]

    subgraph Agua["Servidor Agua"]
        Gateway["Gateway · puerto 8000<br/>Autenticación Bearer"]
        LiteLLM["LiteLLM Proxy"]
        VLLM1["vLLM · puerto 8001<br/>gsi-vllm-model1"]
        VLLM2["vLLM · puerto 8010<br/>gsi-vllm-model2"]
        Ollama1["Ollama local · puerto 11434<br/>ollama1"]
    end

    subgraph Nieve["Servidor Nieve"]
        Ollama2["Ollama remoto · puerto 11434<br/>ollama2"]
    end

    Client --> HTTPS --> Gateway
    Gateway -->|"/v1/chat/completions"| LiteLLM
    LiteLLM --> VLLM1
    LiteLLM --> VLLM2
    LiteLLM -->|"Modelos con prefijo ollama_chat/"| Ollama1
    Gateway -->|"Catálogo general y rutas de ollama1"| Ollama1
    Gateway -->|"Rutas de ollama2"| Ollama2
```

El catálogo general combina los alias de vLLM del YAML con los modelos que devuelve el Ollama de Agua. Las peticiones a `/ollama/ollama2/…` llegan a la API de Ollama en `nieve.dit.upm.es:11434` desde el gateway de Agua. [Arquitectura y despliegue del gateway](../litellm-gateway/README.md#arquitectura)

## 5. Consultar y gestionar modelos

El catálogo general, **GET** `{{base_url}}/v1/models`, devuelve en `data[].id` los alias públicos de vLLM y los modelos instalados en la instancia predeterminada de Ollama. Las altas y bajas en esa instancia se reflejan en la siguiente consulta. Para ver los modelos de otra instancia, consulta su propio listado.

### 5.1. Qué identificador usar en `model`

| Si llamas a | Identificador requerido | Ejemplo |
|---|---|---|
| `POST /v1/chat/completions` con vLLM | Alias público que devuelve el catálogo general | `gsi-vllm-model1` |
| `POST /v1/chat/completions` con Ollama | **Prefijo `ollama_chat/`** seguido del nombre y la etiqueta que devuelve el catálogo general | `ollama_chat/llama3.2:1b` |
| `POST /ollama/<instancia>/v1/chat/completions` | Nombre nativo que devuelve `GET /ollama/<instancia>/v1/models`, sin el prefijo `ollama_chat/` | `llama3.2:1b` |
| Operaciones `/ollama/<instancia>/api/…` | Nombre nativo de esa instancia. En `/api/copy` se usa en `source` y `destination`. | `llama3.2:1b` |

En los ejemplos de curl y PowerShell, sustituye `clave1234` por tu clave de inferencia. Las URLs de Ollama apuntan a Nieve (`ollama2`). Sustituye el alias por `ollama1` para usar Agua. En Postman, define la variable `instancia` con el alias elegido. Ejecuta los comandos de Python desde `GSI-api-example/`. El [script](gestionar_ollama.py) usa `API_KEY` del entorno o de `.env` y solicita la clave si falta.

### 5.2. Consultar el catálogo general

Devuelve los alias públicos de vLLM y los modelos del Ollama predeterminado de Agua.

**curl**

```bash
curl -fsS -X GET 'https://vllm-aire.gsi.upm.es/v1/models' \
  -H 'Authorization: Bearer clave1234'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method GET -Uri 'https://vllm-aire.gsi.upm.es/v1/models' `
  -Headers @{ Authorization = 'Bearer clave1234' }
```

**Postman**

Envía `GET {{base_url}}/v1/models` con autorización Bearer. Deja **Body** vacío.

**Script de Python**

```bash
uv run gestionar_ollama.py GET "/v1/models"
```

### 5.3. Consultar el catálogo de una instancia

Devuelve en `data[].id` los nombres de modelo que puedes usar para chatear en ese Ollama.

**curl**

```bash
curl -fsS -X GET 'https://vllm-aire.gsi.upm.es/ollama/ollama2/v1/models' \
  -H 'Authorization: Bearer clave1234'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method GET -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/v1/models' `
  -Headers @{ Authorization = 'Bearer clave1234' }
```

**Postman**

Envía `GET {{base_url}}/ollama/{{instancia}}/v1/models` con autorización Bearer. Deja **Body** vacío.

**Script de Python**

```bash
uv run gestionar_ollama.py GET "/ollama/ollama2/v1/models"
```

### 5.4. Chatear por la ruta general

El ejemplo usa vLLM. Para chatear con el Ollama predeterminado por esta misma ruta, usa un identificador del catálogo general como `ollama_chat/qwen2.5:0.5b`. Con `stream: false`, el texto completo está en `choices[0].message.content`. Con `stream: true`, recibes eventos SSE con fragmentos en `choices[0].delta.content`.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/v1/chat/completions' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/v1/chat/completions' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}'
```

**Postman**

Envía `POST {{base_url}}/v1/chat/completions` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/v1/chat/completions" --json '{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}'
```

### 5.5. Chatear con un Ollama concreto

Usa el nombre nativo de un modelo instalado en la instancia que elegiste.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/v1/chat/completions' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/v1/chat/completions' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}'
```

**Postman**

Envía `POST {{base_url}}/ollama/{{instancia}}/v1/chat/completions` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/v1/chat/completions" --json '{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explica qué es una API en una frase."}],"stream":false}'
```

### 5.6. Operaciones de gestión

Elige la operación que necesites. Si recibes `401`, revisa la clave de inferencia. Si recibes `404`, comprueba el método, el alias de instancia y la ruta.

#### 5.6.1. Listar modelos instalados

Devuelve los modelos disponibles en el disco de la instancia.

**curl**

```bash
curl -fsS -X GET 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/tags' \
  -H 'Authorization: Bearer clave1234'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method GET -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/tags' `
  -Headers @{ Authorization = 'Bearer clave1234' }
```

**Postman**

Envía `GET {{base_url}}/ollama/{{instancia}}/api/tags` con autorización Bearer. Deja **Body** vacío.

**Script de Python**

```bash
uv run gestionar_ollama.py GET "/ollama/ollama2/api/tags"
```

#### 5.6.2. Listar modelos cargados en memoria

Muestra los modelos que Ollama mantiene cargados en ese momento.

**curl**

```bash
curl -fsS -X GET 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/ps' \
  -H 'Authorization: Bearer clave1234'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method GET -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/ps' `
  -Headers @{ Authorization = 'Bearer clave1234' }
```

**Postman**

Envía `GET {{base_url}}/ollama/{{instancia}}/api/ps` con autorización Bearer. Deja **Body** vacío.

**Script de Python**

```bash
uv run gestionar_ollama.py GET "/ollama/ollama2/api/ps"
```

#### 5.6.3. Consultar los detalles de un modelo

Devuelve los metadatos de un modelo instalado, como su familia y cuantización.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/show' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b"}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/show' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b"}'
```

**Postman**

Envía `POST {{base_url}}/ollama/{{instancia}}/api/show` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"qwen2.5:0.5b"}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/show" --json '{"model":"qwen2.5:0.5b"}'
```

#### 5.6.4. Descargar un modelo

Con `stream: false`, recibes un único resultado al finalizar. Comprueba `status: success` y verifica el modelo en `/api/tags`. Para seguir el progreso en NDJSON, usa `"stream":true` y añade `-N` en curl o `--stream` al comando de Python. [Descarga en Ollama](https://docs.ollama.com/api/pull)

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/pull' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/pull' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b","stream":false}' `
  -TimeoutSec 660
```

**Postman**

Envía `POST {{base_url}}/ollama/{{instancia}}/api/pull` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"qwen2.5:0.5b","stream":false}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/pull" --json '{"model":"qwen2.5:0.5b","stream":false}'
```

#### 5.6.5. Precargar un modelo

Una petición sin `prompt` carga el modelo y `keep_alive: "10m"` lo mantiene en memoria durante diez minutos. Comprueba el resultado en `/api/ps`. [Carga en Ollama](https://docs.ollama.com/faq#how-can-i-preload-a-model-into-ram-to-get-faster-inference)

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}'
```

**Postman**

Envía `POST {{base_url}}/ollama/{{instancia}}/api/generate` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/generate" --json '{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}'
```

#### 5.6.6. Generar texto

Envía un `prompt` a la API nativa de Ollama. Con `stream: false`, el texto generado llega en el campo `response`.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","prompt":"Escribe un saludo breve.","stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b","prompt":"Escribe un saludo breve.","stream":false}'
```

**Postman**

Envía `POST {{base_url}}/ollama/{{instancia}}/api/generate` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"qwen2.5:0.5b","prompt":"Escribe un saludo breve.","stream":false}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/generate" --json '{"model":"qwen2.5:0.5b","prompt":"Escribe un saludo breve.","stream":false}'
```

#### 5.6.7. Liberar memoria

Envía `keep_alive: 0` y omite `prompt` para descargar el modelo de la memoria. El modelo sigue instalado y aparece en `/api/tags`.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}'
```

**Postman**

Envía `POST {{base_url}}/ollama/{{instancia}}/api/generate` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/generate" --json '{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}'
```

#### 5.6.8. Copiar un modelo

Usa un nombre de destino libre en la instancia elegida. Confirma la copia en `/api/tags`.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/copy' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"source":"qwen2.5:0.5b","destination":"copia-prueba"}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/copy' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"source":"qwen2.5:0.5b","destination":"copia-prueba"}'
```

**Postman**

Envía `POST {{base_url}}/ollama/{{instancia}}/api/copy` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"source":"qwen2.5:0.5b","destination":"copia-prueba"}
```

**Script de Python**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/copy" --json '{"source":"qwen2.5:0.5b","destination":"copia-prueba"}'
```

#### 5.6.9. Eliminar un modelo

El ejemplo borra del disco la copia de prueba si la creaste en el paso anterior. Usa el nombre exacto de la copia y vuelve a consultar `/api/tags` para confirmar que desapareció. [Borrado en Ollama](https://docs.ollama.com/api/delete)

**curl**

```bash
curl -fsS -X DELETE 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/delete' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"copia-prueba"}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method DELETE -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/delete' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"copia-prueba"}'
```

**Postman**

Envía `DELETE {{base_url}}/ollama/{{instancia}}/api/delete` con autorización Bearer. En **Body → raw → JSON**, pega el siguiente cuerpo.

```json
{"model":"copia-prueba"}
```

**Script de Python**

```bash
uv run gestionar_ollama.py DELETE "/ollama/ollama2/api/delete" --json '{"model":"copia-prueba"}'
```
