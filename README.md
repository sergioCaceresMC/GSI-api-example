# API de modelos de GSI con LiteLLM y Ollama

Usa Postman o un cliente HTTP similar para consultar el catálogo, enviar mensajes o gestionar modelos Ollama. La misma clave Bearer da acceso a todas estas operaciones.

## Configurar Postman

1. Crea una petición y selecciona el método y la URL de la operación. La URL base de GSI es `https://vllm-aire.gsi.upm.es`.
2. En **Authorization**, selecciona **Bearer Token** y pega la clave de GSI en **Token**. Postman añade el prefijo `Bearer`. [Autenticación Bearer en Postman](https://learning.postman.com/docs/use/send-requests/authorization/authorization-types)
3. Si la petición lleva JSON, elige **Body → raw → JSON** y pega el cuerpo del ejemplo. Para un `GET`, deja el cuerpo vacío. Pulsa **Send**. [Cuerpos JSON en Postman](https://learning.postman.com/docs/use/send-requests/create-requests/parameters/)

Puedes guardar la URL base como variable `base_url` y la clave en Postman Vault. Los ejemplos usan `{{base_url}}` sin una barra final.

## Consultar modelos y chatear

El catálogo general, **GET** `{{base_url}}/v1/models`, devuelve en `data[].id` los alias públicos de vLLM y los modelos instalados en la instancia predeterminada de Ollama. Las altas y bajas en esa instancia se reflejan en la siguiente consulta. Para ver los modelos de otra instancia, consulta su propio listado.

### Qué identificador usar en `model`

| Si llamas a | Identificador requerido | Ejemplo |
|---|---|---|
| `POST /v1/chat/completions` con vLLM | Alias público que devuelve el catálogo general | `gsi-vllm-model1` |
| `POST /v1/chat/completions` con Ollama | **Prefijo `ollama_chat/`** seguido del nombre y la etiqueta que devuelve el catálogo general | `ollama_chat/llama3.2:1b` |
| `POST /ollama/<instancia>/v1/chat/completions` | Nombre nativo que devuelve `GET /ollama/<instancia>/v1/models`, sin el prefijo `ollama_chat/` | `llama3.2:1b` |
| Operaciones `/ollama/<instancia>/api/…` | Nombre nativo de esa instancia. En `/api/copy` se usa en `source` y `destination`. | `llama3.2:1b` |

### Ejemplo de chat en Postman

Selecciona **POST** en `{{base_url}}/v1/chat/completions`, configura la clave Bearer y pega el siguiente cuerpo en **Body → raw → JSON**.

```json
{
  "model": "ollama_chat/llama3.2:1b",
  "messages": [
    {"role": "user", "content": "Explica qué es una API en una frase."}
  ],
  "stream": false
}
```

Con `stream: false`, el texto completo está en `choices[0].message.content`. Con `stream: true`, el chat devuelve eventos SSE con fragmentos en `choices[0].delta.content`.

Para repetir el ejemplo en una instancia concreta, consulta primero **GET** `{{base_url}}/ollama/ollama1/v1/models`. Luego envía el mismo cuerpo a **POST** `{{base_url}}/ollama/ollama1/v1/chat/completions`, cambiando solo `model` a `llama3.2:1b` si esa instancia lo tiene instalado.

## Gestionar una instancia de Ollama

Usa la misma autorización Bearer. Las rutas de esta tabla van después de `{{base_url}}/ollama/ollama1`. Sustituye `ollama1` por el alias de la instancia que quieras gestionar.

| Operación | Método | Ruta relativa | Cuerpo JSON |
|---|---|---|---|
| Listar instalados | GET | `/api/tags` | Vacío |
| Listar cargados en memoria | GET | `/api/ps` | Vacío |
| Ver detalles de un modelo | POST | `/api/show` | `{"model":"qwen2.5:0.5b"}` |
| Descargar un modelo | POST | `/api/pull` | `{"model":"qwen2.5:0.5b","stream":false}` |
| Precargar un modelo | POST | `/api/generate` | `{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}` |
| Generar texto | POST | `/api/generate` | `{"model":"qwen2.5:0.5b","prompt":"Escribe un saludo breve.","stream":false}` |
| Liberar memoria | POST | `/api/generate` | `{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}` |
| Crear una copia | POST | `/api/copy` | `{"source":"qwen2.5:0.5b","destination":"copia-prueba"}` |
| Eliminar la copia del disco | DELETE | `/api/delete` | `{"model":"copia-prueba"}` |

### Descargar, cargar y eliminar en Postman

1. **Descargar.** Envía **POST** a `{{base_url}}/ollama/ollama1/api/pull` con el cuerpo de la tabla. Con `stream: false` recibes un único resultado al finalizar. Comprueba `status: success` y verifica el modelo en **GET** `{{base_url}}/ollama/ollama1/api/tags`. Con `stream: true` recibes el progreso en NDJSON, un objeto JSON por línea. [Descarga en Ollama](https://docs.ollama.com/api/pull)
2. **Cargar y generar.** En `/api/generate`, el cuerpo sin `prompt` precarga el modelo y `keep_alive: "10m"` lo mantiene en memoria durante diez minutos. Comprueba los modelos cargados en `/api/ps`. Si envías un `prompt` con `stream: false`, el texto generado está en el campo `response`. Con `keep_alive: 0` y sin `prompt`, liberas memoria y el modelo sigue apareciendo en `/api/tags`. [Carga y descarga de memoria en Ollama](https://docs.ollama.com/faq#how-can-i-preload-a-model-into-ram-to-get-faster-inference)
3. **Copiar y eliminar.** Usa `/api/copy` para crear un modelo de prueba con un `destination` libre. Comprueba la copia en `/api/tags`. Para borrarla del disco, envía **DELETE** a `{{base_url}}/ollama/ollama1/api/delete` con el nombre exacto de la copia en `model`. Vuelve a listar para confirmar que ha desaparecido. [Borrado en Ollama](https://docs.ollama.com/api/delete)

Si recibes `401`, revisa la clave Bearer. Si recibes `404`, comprueba el método, el alias de instancia y la ruta.

<details>
<summary>Ejemplos de curl para gestionar modelos</summary>

Sustituye `clave1234` por tu clave de GSI y `ollama1` por el alias de la instancia que quieras gestionar. Ejecuta las operaciones que necesites. Si vas a probar el borrado, crea primero la copia de prueba con un nombre que esté libre en esa instancia.

```bash
# Listar modelos instalados.
curl -fsS \
  -H 'Authorization: Bearer clave1234' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/tags

# Listar modelos cargados en memoria.
curl -fsS \
  -H 'Authorization: Bearer clave1234' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/ps

# Ver los detalles de un modelo instalado.
curl -fsS \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b"}' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/show

# Descargar un modelo y mostrar el progreso en NDJSON hasta status: success.
curl -fsSN \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","stream":true}' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/pull

# Precargar el modelo durante diez minutos.
curl -fsS \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/generate

# Generar texto.
curl -fsS \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","prompt":"Escribe un saludo breve.","stream":false}' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/generate

# Liberar memoria manteniendo el modelo instalado.
curl -fsS \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/generate

# Crear una copia de prueba con un nombre libre.
curl -fsS \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"source":"qwen2.5:0.5b","destination":"copia-prueba"}' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/copy

# Eliminar la copia de prueba que acabas de crear.
curl -fsS -X DELETE \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"copia-prueba"}' \
  https://vllm-aire.gsi.upm.es/ollama/ollama1/api/delete
```

</details>

<details>
<summary>Ejemplos desde la terminal con PowerShell o Linux</summary>

Los dos ejemplos consultan el catálogo general y envían un chat a `ollama1`. Para probar otra operación, usa el método, la ruta y el JSON de la tabla.

### PowerShell

```powershell
$baseUrl = 'https://vllm-aire.gsi.upm.es'
$claveSegura = Read-Host 'Clave de GSI' -AsSecureString
$clave = [System.Net.NetworkCredential]::new('', $claveSegura).Password
$headers = @{ Authorization = "Bearer $clave" }

(Invoke-RestMethod -Uri "$baseUrl/v1/models" -Headers $headers).data | Select-Object id

$body = '{"model":"llama3.2:1b","messages":[{"role":"user","content":"Hola"}],"stream":false}'
$respuesta = Invoke-RestMethod -Method Post `
    -Uri "$baseUrl/ollama/ollama1/v1/chat/completions" `
    -Headers $headers -ContentType 'application/json' -Body $body
$respuesta.choices[0].message.content
```

### Linux con Bash y curl

```bash
BASE_URL=https://vllm-aire.gsi.upm.es
read -rsp 'Clave de GSI: ' GSI_KEY
echo
curl -fsS -H "Authorization: Bearer $GSI_KEY" "$BASE_URL/v1/models"

curl -fsS -H "Authorization: Bearer $GSI_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"llama3.2:1b","messages":[{"role":"user","content":"Hola"}],"stream":false}' \
  "$BASE_URL/ollama/ollama1/v1/chat/completions"
unset GSI_KEY
```

</details>

## Cliente Python

<details>
<summary>Ejecutar el cliente desde la terminal</summary>

Necesitas Python 3.12 o superior y [uv](https://docs.astral.sh/uv/getting-started/installation/). Si aún no tienes un `.env`, créalo desde la plantilla en la raíz del proyecto.

```powershell
Copy-Item .env.example .env
```

En `.env`, sustituye `API_MODEL` por un identificador de GSI y `API_KEY` por tu clave de inferencia. Para Ollama, la configuración tendrá la forma `API_MODEL=ollama_chat/llama3.2:1b`. `API_URL` acepta tanto `https://vllm-aire.gsi.upm.es/v1/chat/completions` como la base `https://vllm-aire.gsi.upm.es/v1`. Guarda la clave solo en tu entorno o en el archivo `.env`, que Git ignora. Para usar una instancia concreta, configura `API_URL=https://vllm-aire.gsi.upm.es/ollama/ollama1/v1` y el nombre nativo en `API_MODEL`, por ejemplo `llama3.2:1b`.

```powershell
uv sync
uv run main.py
```

### Probar varios modelos automáticamente

Edita `API_MODELS` directamente en [`.env.example`](.env.example). Escribe los identificadores separados por comas. Si `API_URL` usa la base general `/v1`, conserva el prefijo `ollama_chat/` de cada modelo de Ollama. Si apunta a una instancia concreta, usa los nombres nativos de esa instancia.

```dotenv
API_MODELS=ollama_chat/llama3.2:1b,ollama_chat/qwen2.5:0.5b
```

Ejecuta el script desde la raíz del proyecto.

```powershell
uv run probar_modelos.py
```

El script lee la lista de `.env.example` cada vez que se ejecuta. Lanza `main.py` con la misma pregunta y un `API_MODEL` distinto por ejecución. La URL y la clave siguen saliendo de `.env` o del entorno. Si falla un modelo, continúa con el siguiente y muestra un resumen. Devuelve `0` si todas las consultas se completan, `1` si alguna falla o `2` si la lista está vacía o falta.

</details>
