# comfy-cloud-cli

**Languages:** English (this file) · [简体中文](README.zh.md)

`comfycloud` is a small Typer-based CLI that mirrors the **Comfy Cloud HTTP API** described in the official OpenAPI document ([openapi-cloud.yaml](https://docs.comfy.org/openapi-cloud.yaml)). It prints **JSON envelopes** by default so agents (Cursor, OpenClaw, Codex, etc.) can parse output reliably.

**Scope:** HTTP endpoints from OpenAPI only (no WebSocket `/ws`).  
**Base URL:** `https://cloud.comfy.org` (override with `--base-url` or `COMFY_CLOUD_BASE_URL`).

## Comfy Cloud: free tier and API access (facts)

The points below follow **published Comfy documentation** and **observed API responses** (plans and policies can change — re-check the linked pages).

1. **Subscription wording in the Cloud API docs** — Official documentation states that **running workflows via the Comfy Cloud API requires an active Comfy Cloud subscription** and refers readers to pricing: [Cloud API Overview](https://docs.comfy.org/development/cloud/overview), [Cloud API Reference](https://docs.comfy.org/development/cloud/api-reference) (both include a “Subscription Required” style notice for API workflow usage).

2. **A $0 “Free” plan on the pricing page** — Comfy’s public pricing lists a **Free** tier ($0/month) with a monthly credit allowance and links to start: [Comfy Cloud Pricing](https://www.comfy.org/cloud/pricing).

3. **What the Free tier is for (product announcement)** — Comfy’s announcement describes **monthly free credits**, **Google sign-in**, and using Comfy Cloud **without a credit card** to run workflows in the **hosted product** (templates, models, etc.): [Free Tier Arrives in Comfy Cloud](https://blog.comfy.org/p/free-tier-arrives-in-comfy-cloud).

4. **`X-API-Key` may be rejected on Free tier (observed)** — The API can return **HTTP 403** with a JSON body such as **`API key authentication is not available for free tier accounts`**. That is a **server-side product rule**: **API key authentication is not offered on that tier**, not necessarily “wrong key format” (which would more often look like **401**).

5. **Documented programmatic auth is still the API key** — The Cloud API is documented as **`X-API-Key` on HTTPS**. Official WebSocket examples for live progress also pass the **same API key** as a **`token`** query parameter — they are **not** documented as a separate, API-key-free path for free-tier automation: [Cloud API Reference](https://docs.comfy.org/development/cloud/api-reference).

6. **What this repository does / does not do** — `comfycloud` targets the **documented HTTP surface + `X-API-Key`**. It does **not** drive the **browser-only** signed-in session you get at [cloud.comfy.org](https://cloud.comfy.org/).

7. **Not the same thing as self-hosted ComfyUI** — The open-source **ComfyUI** project can be run **locally** or on infrastructure you control; that is a **different deployment model** than calling **Comfy Cloud’s** hosted `cloud.comfy.org` API under the rules above.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"   # omit [dev] if you do not need tests
```

## Authentication

Create an API key at [platform.comfy.org/profile/api-keys](https://platform.comfy.org/profile/api-keys).

**Option A — `.env` file (recommended for local use):**

```bash
cp .env.example .env
# Edit `.env` and set COMFY_API_KEY=...  (`.env` is listed in `.gitignore` — do not commit it.)
comfycloud user me
```

The `comfycloud` entrypoint loads `.env` from the current working directory (or a parent) via [python-dotenv](https://github.com/theskumar/python-dotenv). Variables already set in your shell are **not** overridden by `.env`.

**Account tier:** On **Free** tier, `X-API-Key` calls often return **403** (`API key authentication is not available for free tier accounts`). Use a **paid plan that enables API keys** for this CLI, or use Comfy Cloud via the **web app** per your tier. Details: [Comfy Cloud: free tier and API access (facts)](#comfy-cloud-free-tier-and-api-access-facts). Account and billing: [platform.comfy.org](https://platform.comfy.org/).

**Option B — shell / inline:**

```bash
export COMFY_API_KEY="your-key"
# or pass each time:
comfycloud --api-key "$COMFY_API_KEY" user me
```

## Global flags

| Flag | Purpose |
|------|---------|
| `--api-key` | `X-API-Key` (env: `COMFY_API_KEY`) |
| `--base-url` | API root (env: `COMFY_CLOUD_BASE_URL`) |
| `--timeout` | HTTP timeout seconds (default 120) |
| `--max-retries` | Retries on 429 / 5xx (default 4) |
| `--raw` | Print raw response body (no JSON envelope) |
| `--verbose` | Add `verbose` field to JSON envelope |

**Note:** The HTTP client uses `trust_env=False` so system proxy variables do not require optional `socksio` dependencies. If you need proxies, extend the client locally or open an issue.

## Troubleshooting

| Symptom | Likely cause |
|---------|----------------|
| `403` + `API key authentication is not available for free tier accounts` | Documented product behavior for **Free** tier: **no `X-API-Key` access** for that account class. Use the **web UI** on Free, or **upgrade** for API keys. See [facts section](#comfy-cloud-free-tier-and-api-access-facts). |
| `401` / invalid key | Wrong or revoked key; create a new one at [API keys](https://platform.comfy.org/profile/api-keys). |
| `exit code 3` | Network / TLS / DNS; check connectivity to `https://cloud.comfy.org`. |

## JSON envelope

Successful call:

```json
{
  "ok": true,
  "status_code": 200,
  "headers": { "content-type": "application/json" },
  "data": { }
}
```

Failure:

```json
{
  "ok": false,
  "status_code": 401,
  "headers": { },
  "error": { "code": "...", "message": "..." }
}
```

Binary bodies (e.g. previews) are returned as metadata plus Base64 under `data` unless you pass `--raw`.

Exit codes: `0` success, `1` HTTP error response, `2` usage, `3` network error.

## Command map (OpenAPI → CLI)

### workflow

| HTTP | Path | Command |
|------|------|---------|
| POST | `/api/prompt` | `comfycloud workflow prompt-submit --body-file workflow.json` |
| GET | `/api/prompt` | `comfycloud workflow prompt-get` |
| GET | `/api/workflow_templates` | `comfycloud workflow templates-get` |
| GET | `/api/global_subgraphs` | `comfycloud workflow global-subgraphs-list` |
| GET | `/api/global_subgraphs/{id}` | `comfycloud workflow global-subgraphs-get SUBGRAPH_ID` |

### job

| HTTP | Path | Command |
|------|------|---------|
| POST | `/api/history` | `comfycloud job history-manage --body-file req.json` |
| GET | `/api/history_v2` | `comfycloud job history-v2-list [--max-items N] [--offset N]` |
| GET | `/api/history_v2/{prompt_id}` | `comfycloud job history-v2-get PROMPT_ID` |
| GET | `/api/jobs` | `comfycloud job jobs-list [--status a,b] ...` |
| GET | `/api/jobs/{job_id}` | `comfycloud job jobs-get JOB_UUID` |
| GET | `/api/queue` | `comfycloud job queue-get` |
| POST | `/api/queue` | `comfycloud job queue-manage --body-file req.json` |
| POST | `/api/interrupt` | `comfycloud job interrupt` |
| GET | `/api/job/{job_id}/status` | `comfycloud job job-status JOB_UUID` |

### asset

| HTTP | Path | Command |
|------|------|---------|
| GET | `/api/assets` | `comfycloud asset list [--include-tags t1,t2] ...` |
| POST | `/api/assets` (multipart) | `comfycloud asset upload-multipart --file ./x.png [--tags output,temp]` |
| POST | `/api/assets` (JSON) | `comfycloud asset upload-json --body-file url-import.json` |
| POST | `/api/assets/from-hash` | `comfycloud asset from-hash --body-file body.json` |
| GET | `/api/assets/remote-metadata` | `comfycloud asset remote-metadata --url 'https://...'` |
| POST | `/api/assets/download` | `comfycloud asset download --body-file body.json` |
| GET | `/api/assets/{id}` | `comfycloud asset get ASSET_UUID` |
| PUT | `/api/assets/{id}` | `comfycloud asset update ASSET_UUID --body-file body.json` |
| DELETE | `/api/assets/{id}` | `comfycloud asset delete ASSET_UUID` |
| POST | `/api/assets/{id}/tags` | `comfycloud asset tags-add ASSET_UUID --body '{"tags":["x"]}'` |
| DELETE | `/api/assets/{id}/tags` | `comfycloud asset tags-remove ASSET_UUID --body-file body.json` |
| GET | `/api/tags` | `comfycloud asset tags-list` |
| GET | `/api/assets/tags/refine` | `comfycloud asset tags-refine ...` |
| HEAD | `/api/assets/hash/{hash}` | `comfycloud asset hash-exists 'blake3:...'` |

### file

| HTTP | Path | Command |
|------|------|---------|
| GET | `/api/view` | `comfycloud file view --filename NAME [--type output] ...` |
| GET | `/api/files/mask-layers` | `comfycloud file mask-layers --filename HASH.png` |
| POST | `/api/upload/image` | `comfycloud file upload-image --image ./a.png` |
| POST | `/api/upload/mask` | `comfycloud file upload-mask --image m.png --original-ref '{...json...}'` |

### model (experimental)

| HTTP | Path | Command |
|------|------|---------|
| GET | `/api/experiment/models` | `comfycloud model folders` |
| GET | `/api/experiment/models/{folder}` | `comfycloud model list checkpoints` |
| GET | `/api/experiment/models/preview/...` | `comfycloud model preview FOLDER INDEX FILENAME` |

### node

| HTTP | Path | Command |
|------|------|---------|
| GET | `/api/object_info` | `comfycloud node object-info` |
| GET | `/api/features` | `comfycloud node features` |

### user

| HTTP | Path | Command |
|------|------|---------|
| GET | `/api/user` | `comfycloud user me` |
| GET | `/api/userdata` | `comfycloud user userdata-list --dir 'workflows/'` |
| GET | `/api/userdata/{file}` | `comfycloud user userdata-get 'workflows/foo.json'` |
| POST | `/api/userdata/{file}` | `comfycloud user userdata-upload 'workflows/foo.json' --body-file ./foo.json` |
| DELETE | `/api/userdata/{file}` | `comfycloud user userdata-delete 'workflows/foo.json'` |

### system

| HTTP | Path | Command |
|------|------|---------|
| GET | `/api/system_stats` | `comfycloud system stats` |

## Agent usage pattern

1. `export COMFY_API_KEY=...` (never echo the key into logs).
2. Run read-only discovery: `comfycloud node object-info`, `comfycloud model folders`.
3. Submit work: `comfycloud workflow prompt-submit --body-file graph.json`.
4. Track execution: `comfycloud job job-status JOB_UUID` and `comfycloud job queue-get`.
5. Fetch outputs / history: `comfycloud job history-v2-get PROMPT_ID` or `comfycloud file view --filename ...`.

Prefer `--body-file` over inline `--body` to avoid shell-escaping bugs.

## OpenAPI parity test

[`docs/openapi-cloud.yaml`](docs/openapi-cloud.yaml) is vendored for offline tests.  
`pytest` asserts the spec’s HTTP operations equal the tracked set in `comfy_cloud_cli.openapi_coverage`.

## References

- [Comfy Cloud API overview](https://docs.comfy.org/development/cloud/overview) (subscription notice, base URL, auth)
- [Comfy Cloud API reference](https://docs.comfy.org/development/cloud/api-reference) (examples, WebSocket `token`, HTTP errors)
- [Comfy Cloud Pricing](https://www.comfy.org/cloud/pricing) (Free vs paid tiers)
- [Free Tier Arrives in Comfy Cloud](https://blog.comfy.org/p/free-tier-arrives-in-comfy-cloud) (announcement / FAQ)
- [Get current prompt execution](https://docs.comfy.org/api-reference/cloud/workflow/get-information-about-current-prompt-execution)
- [Documentation index (llms.txt)](https://docs.comfy.org/llms.txt)

## Agent Skill

See [`.cursor/skills/comfy-cloud-cli/SKILL.md`](.cursor/skills/comfy-cloud-cli/SKILL.md) for Cursor/OpenClaw-oriented instructions.
