---
name: comfy-cloud-cli
description: >-
  Runs and interprets the Comfy Cloud HTTP API through the `comfycloud` CLI
  (Typer) against https://cloud.comfy.org with X-API-Key auth, JSON envelopes,
  and full OpenAPI parity for workflow submission, jobs, queue/history,
  assets, legacy file uploads, models, nodes, userdata, and system stats. Use
  when the user mentions Comfy Cloud, cloud.comfy.org, ComfyUI cloud workflows,
  API keys from platform.comfy.org, job status, execution queue, assets/tags,
  or when direct HTTP calls would be brittle for an agent.
---

# Comfy Cloud CLI (agent skill)

## Preconditions

- Install the package from this repository (`pip install -e .`) so `comfycloud` is on `PATH`.
- Set `COMFY_API_KEY` or pass `--api-key` on every invocation. For local use, copy `.env.example` to **`.env`** (gitignored) and put `COMFY_API_KEY=...` there; the CLI loads `.env` on startup.
- If the API returns **403** with `API key authentication is not available for free tier accounts`, the account tier does not allow `X-API-Key` access — this is a platform limit, not a CLI bug; user must upgrade or use tier-supported access.
- Default base URL is `https://cloud.comfy.org`; override with `--base-url` only if the user provides another host.

## Hard rules

1. Prefer **`comfycloud …`** over hand-written `curl` so paths, methods, and JSON bodies stay aligned with [Comfy Cloud OpenAPI](https://docs.comfy.org/openapi-cloud.yaml).
2. Prefer **`--body-file`** for JSON payloads to avoid shell escaping mistakes.
3. Parse **stdout as JSON** unless `--raw` was used intentionally.
4. Treat **exit codes**: `0` ok, `1` HTTP error (see envelope `error`), `3` network.
5. This CLI does **not** cover WebSocket `/ws`; if the user needs live streaming progress, say so and point them to official docs.

## Response shape

Unless `--raw` is set, each command prints one JSON object:

- `ok`, `status_code`, `headers` (lowercased keys), and either `data` or `error`.

## Typical flows

### Discover

```bash
comfycloud node object-info
comfycloud model folders
comfycloud user me
```

### Run a workflow

```bash
comfycloud workflow prompt-submit --body-file prompt.json
```

Then poll:

```bash
comfycloud job job-status JOB_UUID
comfycloud job queue-get
```

### History and outputs

```bash
comfycloud job history-v2-list --max-items 20
comfycloud job history-v2-get PROMPT_ID
comfycloud file view --filename OUTPUT.png --type output
```

### Assets

```bash
comfycloud asset list --include-tags output --limit 50
comfycloud asset upload-multipart --file ./x.png --tags output
```

## Where to look next

- Command inventory and HTTP mapping: [`reference.md`](reference.md)
- Human-oriented install and tables: [`README.md` (English)](../../../README.md) · [`README.zh.md` (简体中文)](../../../README.zh.md)
