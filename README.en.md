# GSI Model API with LiteLLM and Ollama

[Español](README.md)

Use Postman or a similar HTTP client to browse the model catalog, send messages, and manage Ollama models. The same Bearer token grants access to all these operations.

## Table of contents

- [1. Python client with LangChain](#1-python-client-with-langchain)
  - [1.1. Run the client from the terminal](#11-run-the-client-from-the-terminal)
  - [1.2. Test multiple models automatically](#12-test-multiple-models-automatically)
- [2. Set up Postman](#2-set-up-postman)
- [3. Choose the Ollama instance on Agua or Nieve](#3-choose-the-ollama-instance-on-agua-or-nieve)
- [4. Use vLLM](#4-use-vllm)
- [5. Browse and manage models](#5-browse-and-manage-models)
  - [5.1. Which identifier to use in `model`](#51-which-identifier-to-use-in-model)
  - [5.2. Browse the general model catalog](#52-browse-the-general-model-catalog)
  - [5.3. Browse an instance's model catalog](#53-browse-an-instances-model-catalog)
  - [5.4. Chat through the general endpoint](#54-chat-through-the-general-endpoint)
  - [5.5. Chat with a specific Ollama instance](#55-chat-with-a-specific-ollama-instance)
  - [5.6. Model management](#56-model-management)
    - [5.6.1. List installed models](#561-list-installed-models)
    - [5.6.2. List models loaded into memory](#562-list-models-loaded-into-memory)
    - [5.6.3. View model details](#563-view-model-details)
    - [5.6.4. Download a model](#564-download-a-model)
    - [5.6.5. Preload a model](#565-preload-a-model)
    - [5.6.6. Generate text](#566-generate-text)
    - [5.6.7. Free model memory](#567-free-model-memory)
    - [5.6.8. Copy a model](#568-copy-a-model)
    - [5.6.9. Delete a model](#569-delete-a-model)

## 1. Python client with LangChain

### 1.1. Run the client from the terminal

You need Python 3.12 or later and [uv](https://docs.astral.sh/uv/getting-started/installation/). If you need a `.env` file, create one from the template in the project root.

```powershell
Copy-Item .env.example .env
```

In `.env`, set `API_MODEL` to a GSI model identifier and `API_KEY` to your inference key. On the general Ollama route, use an identifier such as `API_MODEL=ollama_chat/llama3.2:1b`. `API_URL` accepts both `https://vllm-aire.gsi.upm.es/v1/chat/completions` and the base URL `https://vllm-aire.gsi.upm.es/v1`. Keep your key in your environment or in `.env`, which Git ignores. To select Agua or Nieve, use the base URL from the [instance table](#3-choose-the-ollama-instance-on-agua-or-nieve) and set `API_MODEL` to the native name returned by that instance's catalog. The following example uses Nieve and assumes the model is installed there.

```dotenv
API_URL=https://vllm-aire.gsi.upm.es/ollama/ollama2/v1
API_MODEL=qwen2.5:0.5b
API_KEY=your-inference-key
```

```powershell
uv sync
uv run main.py
```

### 1.2. Test multiple models automatically

Edit `API_MODELS` directly in [`.env.example`](.env.example). Separate the identifiers with commas. If `API_URL` uses the general `/v1` base URL, keep the `ollama_chat/` prefix for each Ollama model. If it points to a specific instance, use that instance's native model names.

```dotenv
API_MODELS=ollama_chat/llama3.2:1b,ollama_chat/qwen2.5:0.5b
```

For a specific instance, the same list would be `API_MODELS=llama3.2:1b,qwen2.5:0.5b` if both models are installed there. Run the script from the project root.

```powershell
uv run probar_modelos.py
```

The script reads the list from `.env.example` on each run. It runs `main.py` once per model with the same question and a different `API_MODEL`. It reads the URL and key from `.env` or the environment. If a model fails, the script moves on to the next one and prints a summary. It exits with `0` if all requests succeed, `1` if any request fails, or `2` if the list is empty or missing.

## 2. Set up Postman

1. Create a request and select the method and URL for the operation. The GSI base URL is `https://vllm-aire.gsi.upm.es`.
2. Under **Authorization**, select **Bearer Token** and paste your GSI key into **Token**. Postman adds the `Bearer` prefix. [Bearer authentication in Postman](https://learning.postman.com/docs/use/send-requests/authorization/authorization-types)
3. If the request takes JSON, choose **Body → raw → JSON** and paste the example body. For a `GET` request, leave the body empty. Click **Send**. [JSON request bodies in Postman](https://learning.postman.com/docs/use/send-requests/create-requests/parameters/)

You can store the base URL in a `base_url` variable and the key in Postman Vault. The examples use `{{base_url}}` without a trailing slash.

## 3. Choose the Ollama instance on Agua or Nieve

Use the same domain and inference key from the Agua gateway for both instances. The alias in the URL determines which instance handles the request. The Nieve route is available once the YAML containing `ollama2` is deployed on the Agua gateway. [Gateway configuration](../litellm-gateway/config.yaml)

| Host | Alias | Client base `API_URL` | Catalog in Postman |
|---|---|---|---|
| Agua | `ollama1` | `https://vllm-aire.gsi.upm.es/ollama/ollama1/v1` | `GET {{base_url}}/ollama/ollama1/v1/models` |
| Nieve | `ollama2` | `https://vllm-aire.gsi.upm.es/ollama/ollama2/v1` | `GET {{base_url}}/ollama/ollama2/v1/models` |

## 4. Use vLLM

Call `GET https://vllm-aire.gsi.upm.es/v1/models` and select a vLLM alias from `data[].id`. The gateway YAML configures `gsi-vllm-model1` and `gsi-vllm-model2`. Send the alias as `model` to `POST /v1/chat/completions` using the Agua gateway's inference key. [Configured aliases](../litellm-gateway/config.yaml)

To run `uv run main.py` with vLLM, use the following settings in `.env`.

```dotenv
API_URL=https://vllm-aire.gsi.upm.es/v1
API_MODEL=gsi-vllm-model1
API_KEY=your-inference-key
```

## 5. Browse and manage models

The general catalog, **GET** `{{base_url}}/v1/models`, returns the public vLLM aliases and the models installed on the default Ollama instance in `data[].id`. The next request reflects additions and removals on that instance. To see the models on another instance, query its own catalog.

### 5.1. Which identifier to use in `model`

| Endpoint | Required identifier | Example |
|---|---|---|
| `POST /v1/chat/completions` with vLLM | Public alias returned by the general catalog | `gsi-vllm-model1` |
| `POST /v1/chat/completions` with Ollama | **`ollama_chat/` prefix** followed by the name and tag returned by the general catalog | `ollama_chat/llama3.2:1b` |
| `POST /ollama/<instancia>/v1/chat/completions` | Native name returned by `GET /ollama/<instancia>/v1/models`, without the `ollama_chat/` prefix | `llama3.2:1b` |
| Operations `/ollama/<instancia>/api/…` | Native name on that instance. In `/api/copy`, use native names for `source` and `destination`. | `llama3.2:1b` |

In the curl and PowerShell examples, replace `clave1234` with your inference key. The Ollama URLs point to Nieve (`ollama2`). Use `ollama1` to select Agua. In Postman, set the `instancia` variable to the alias you want. Run the Python commands from `GSI-api-example/`. The [script](gestionar_ollama.py) reads `API_KEY` from the environment or `.env` and prompts for it if it is missing.

### 5.2. Browse the general model catalog

This endpoint returns public vLLM aliases and models from the default Ollama instance on Agua.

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

Send `GET {{base_url}}/v1/models` with Bearer authentication. Leave **Body** empty.

**Python script**

```bash
uv run gestionar_ollama.py GET "/v1/models"
```

### 5.3. Browse an instance's model catalog

The `data[].id` field contains the model names you can use to chat with this Ollama instance.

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

Send `GET {{base_url}}/ollama/{{instancia}}/v1/models` with Bearer authentication. Leave **Body** empty.

**Python script**

```bash
uv run gestionar_ollama.py GET "/ollama/ollama2/v1/models"
```

### 5.4. Chat through the general endpoint

This example uses vLLM. To chat with the default Ollama instance through the same endpoint, use an identifier from the general catalog, such as `ollama_chat/qwen2.5:0.5b`. With `stream: false`, the full response text is in `choices[0].message.content`. With `stream: true`, SSE events carry text fragments in `choices[0].delta.content`.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/v1/chat/completions' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/v1/chat/completions' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}'
```

**Postman**

Send `POST {{base_url}}/v1/chat/completions` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/v1/chat/completions" --json '{"model":"gsi-vllm-model1","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}'
```

### 5.5. Chat with a specific Ollama instance

Use the native name of a model installed on the instance you selected.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/v1/chat/completions' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/v1/chat/completions' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}'
```

**Postman**

Send `POST {{base_url}}/ollama/{{instancia}}/v1/chat/completions` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/v1/chat/completions" --json '{"model":"qwen2.5:0.5b","messages":[{"role":"user","content":"Explain what an API is in one sentence."}],"stream":false}'
```

### 5.6. Model management

Choose the operation you need. If you receive `401`, check the inference key. If you receive `404`, check the HTTP method, instance alias, and path.

#### 5.6.1. List installed models

This endpoint lists the models installed on the instance's disk.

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

Send `GET {{base_url}}/ollama/{{instancia}}/api/tags` with Bearer authentication. Leave **Body** empty.

**Python script**

```bash
uv run gestionar_ollama.py GET "/ollama/ollama2/api/tags"
```

#### 5.6.2. List models loaded into memory

This endpoint lists the models Ollama currently holds in memory.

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

Send `GET {{base_url}}/ollama/{{instancia}}/api/ps` with Bearer authentication. Leave **Body** empty.

**Python script**

```bash
uv run gestionar_ollama.py GET "/ollama/ollama2/api/ps"
```

#### 5.6.3. View model details

This endpoint returns metadata for an installed model, such as its family and quantization.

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

Send `POST {{base_url}}/ollama/{{instancia}}/api/show` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"qwen2.5:0.5b"}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/show" --json '{"model":"qwen2.5:0.5b"}'
```

#### 5.6.4. Download a model

With `stream: false`, you receive a single response when the download finishes. Check for `status: success` and verify the model in `/api/tags`. To follow progress as NDJSON, use `"stream":true` and add `-N` to curl or `--stream` to the Python command. [Ollama model downloads](https://docs.ollama.com/api/pull)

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

Send `POST {{base_url}}/ollama/{{instancia}}/api/pull` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"qwen2.5:0.5b","stream":false}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/pull" --json '{"model":"qwen2.5:0.5b","stream":false}'
```

#### 5.6.5. Preload a model

A request without a `prompt` loads the model, and `keep_alive: "10m"` keeps it in memory for ten minutes. Check the result in `/api/ps`. [Preloading models in Ollama](https://docs.ollama.com/faq#how-can-i-preload-a-model-into-ram-to-get-faster-inference)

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

Send `POST {{base_url}}/ollama/{{instancia}}/api/generate` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/generate" --json '{"model":"qwen2.5:0.5b","keep_alive":"10m","stream":false}'
```

#### 5.6.6. Generate text

Send a `prompt` to the native Ollama API. With `stream: false`, the generated text appears in the `response` field.

**curl**

```bash
curl -fsS -X POST 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' \
  -H 'Authorization: Bearer clave1234' \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:0.5b","prompt":"Write a short greeting.","stream":false}'
```

**PowerShell**

```powershell
Invoke-RestMethod -Method POST -Uri 'https://vllm-aire.gsi.upm.es/ollama/ollama2/api/generate' `
  -Headers @{ Authorization = 'Bearer clave1234' } `
  -ContentType 'application/json' `
  -Body '{"model":"qwen2.5:0.5b","prompt":"Write a short greeting.","stream":false}'
```

**Postman**

Send `POST {{base_url}}/ollama/{{instancia}}/api/generate` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"qwen2.5:0.5b","prompt":"Write a short greeting.","stream":false}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/generate" --json '{"model":"qwen2.5:0.5b","prompt":"Write a short greeting.","stream":false}'
```

#### 5.6.7. Free model memory

Send `keep_alive: 0` and omit `prompt` to unload the model from memory. It stays installed and still appears in `/api/tags`.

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

Send `POST {{base_url}}/ollama/{{instancia}}/api/generate` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/generate" --json '{"model":"qwen2.5:0.5b","keep_alive":0,"stream":false}'
```

#### 5.6.8. Copy a model

Use a destination name that is available on the selected instance. Verify the copy in `/api/tags`.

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

Send `POST {{base_url}}/ollama/{{instancia}}/api/copy` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"source":"qwen2.5:0.5b","destination":"copia-prueba"}
```

**Python script**

```bash
uv run gestionar_ollama.py POST "/ollama/ollama2/api/copy" --json '{"source":"qwen2.5:0.5b","destination":"copia-prueba"}'
```

#### 5.6.9. Delete a model

This example deletes the test copy from disk if you created it in the previous step. Use the exact name of the copy and query `/api/tags` again to confirm that it is gone. [Deleting models in Ollama](https://docs.ollama.com/api/delete)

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

Send `DELETE {{base_url}}/ollama/{{instancia}}/api/delete` with Bearer authentication. Paste the following body into **Body → raw → JSON**.

```json
{"model":"copia-prueba"}
```

**Python script**

```bash
uv run gestionar_ollama.py DELETE "/ollama/ollama2/api/delete" --json '{"model":"copia-prueba"}'
```
