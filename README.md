# API de modelos de GSI con LiteLLM y Ollama

Este tutorial usa PowerShell para consultar los modelos de GSI mediante LiteLLM, administrar una instancia local de Ollama por HTTP y ejecutar la misma prueba con varios modelos.

## Consultar modelos en GSI

Usa la clave de inferencia que te haya proporcionado GSI. El listado devuelve los identificadores que puedes enviar en el campo `model`. Para modelos de Ollama a través de LiteLLM, usa el identificador completo con el prefijo `ollama_chat/`, por ejemplo `ollama_chat/llama3.2:1b`.

```powershell
$gsi = 'https://vllm-aire.gsi.upm.es/v1'
$claveSegura = Read-Host 'Clave de inferencia de GSI' -AsSecureString
$clave = [System.Net.NetworkCredential]::new('', $claveSegura).Password
$headers = @{ Authorization = "Bearer $clave" }
$modelos = (Invoke-RestMethod -Uri "$gsi/models" -Headers $headers).data
$modelos | Select-Object -ExpandProperty id
```

En la misma terminal, introduce uno de los identificadores del listado y envía una pregunta a `POST /v1/chat/completions`.

```powershell
$modeloGsi = Read-Host 'Identificador (id) del modelo'
$body = @{
    model = $modeloGsi
    messages = @(@{ role = 'user'; content = 'Explica qué es una API en una frase.' })
    stream = $false
} | ConvertTo-Json -Depth 4

$respuesta = Invoke-RestMethod -Method Post -Uri "$gsi/chat/completions" -Headers $headers -ContentType 'application/json; charset=utf-8' -Body $body
$respuesta.choices[0].message.content
```

Un `401` indica que falta la clave de inferencia o que es inválida. El acceso HTTP de GSI se limita al catálogo y a inferencia. [Pasarela LiteLLM de GSI](https://github.com/sergioCaceresMC/GSI-vllm-admin-panel/blob/ba16e02ab577decdeaef4e6e4b849e810d7dd768/gateway/server.py)

## Administrar modelos en Ollama local

Ejecuta estos ejemplos con Ollama en marcha en tu equipo. Las operaciones actúan sobre la instancia local en `127.0.0.1:11434` y usan el nombre nativo del modelo, por ejemplo `llama3.2:1b`.

### Instalar y listar

`POST /api/pull` descarga el modelo. Con `stream: false`, la petición devuelve un único resultado al finalizar. Comprueba que `status` sea `success` y consulta los modelos instalados con `GET /api/tags`. [Descarga en Ollama](https://docs.ollama.com/api/pull)

```powershell
$ollama = 'http://127.0.0.1:11434'
$modeloOllama = 'llama3.2:1b'
$json = 'application/json'
$pull = @{ model = $modeloOllama; stream = $false } | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "$ollama/api/pull" -ContentType $json -Body $pull
(Invoke-RestMethod -Uri "$ollama/api/tags").models | Select-Object name
```

### Cargar en memoria y probar

Envía `POST /api/generate` sin `prompt` para precargar el modelo. `keep_alive: "10m"` lo conserva en memoria durante diez minutos y `GET /api/ps` muestra los modelos cargados. Usa `POST /api/chat` para comprobar que responde. [Precarga en Ollama](https://docs.ollama.com/faq#how-can-i-preload-a-model-into-ollama-to-get-faster-response-times)

```powershell
$carga = @{ model = $modeloOllama; keep_alive = '10m'; stream = $false } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$ollama/api/generate" -ContentType $json -Body $carga
(Invoke-RestMethod -Uri "$ollama/api/ps").models | Select-Object name

$chat = @{
    model = $modeloOllama
    messages = @(@{ role = 'user'; content = '¿Qué es una API?' })
    stream = $false
} | ConvertTo-Json -Depth 4

(Invoke-RestMethod -Method Post -Uri "$ollama/api/chat" -ContentType 'application/json; charset=utf-8' -Body $chat).message.content
```

### Liberar memoria y borrar del disco

Con `keep_alive: 0`, `POST /api/generate` libera la memoria y conserva el modelo instalado. Si también quieres eliminarlo del disco, ejecuta por separado `DELETE /api/delete` para el modelo de prueba y revisa el listado de instalados. [Borrado en Ollama](https://docs.ollama.com/api/delete)

```powershell
$liberacion = @{ model = $modeloOllama; keep_alive = 0; stream = $false } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$ollama/api/generate" -ContentType $json -Body $liberacion
(Invoke-RestMethod -Uri "$ollama/api/ps").models | Select-Object name
```

```powershell
$borrado = @{ model = $modeloOllama } | ConvertTo-Json
Invoke-RestMethod -Method Delete -Uri "$ollama/api/delete" -ContentType $json -Body $borrado
(Invoke-RestMethod -Uri "$ollama/api/tags").models | Select-Object name
```

## Ejecutar el cliente Python

Necesitas Python 3.12 o superior y [uv](https://docs.astral.sh/uv/getting-started/installation/). Si aún no tienes un `.env`, créalo desde la plantilla en la raíz del proyecto.

```powershell
Copy-Item .env.example .env
```

En `.env`, sustituye `API_MODEL` por un identificador de GSI y `API_KEY` por tu clave de inferencia. Para Ollama, la configuración tendrá la forma `API_MODEL=ollama_chat/llama3.2:1b`. `API_URL` acepta tanto `https://vllm-aire.gsi.upm.es/v1/chat/completions` como la base `https://vllm-aire.gsi.upm.es/v1`. Guarda la clave solo en tu entorno o en el archivo `.env`, que Git ignora.

```powershell
uv sync
uv run main.py
```

### Probar varios modelos automáticamente

Edita `API_MODELS` directamente en [`.env.example`](.env.example). Escribe los identificadores del catálogo de GSI separados por comas y conserva el prefijo `ollama_chat/` de cada modelo de Ollama.

```dotenv
API_MODELS=ollama_chat/llama3.2:1b,ollama_chat/qwen2.5:0.5b
```

Ejecuta el script desde la raíz del proyecto.

```powershell
uv run probar_modelos.py
```

El script lee la lista de `.env.example` cada vez que se ejecuta. Lanza `main.py` con la misma pregunta y un `API_MODEL` distinto por ejecución. La URL y la clave siguen saliendo de `.env` o del entorno. Si falla un modelo, continúa con el siguiente y muestra un resumen. Devuelve `0` si todas las consultas se completan, `1` si alguna falla o `2` si la lista está vacía o falta.
