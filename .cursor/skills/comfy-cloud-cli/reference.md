# `comfycloud` command reference

All commands target the OpenAPI in [`docs/openapi-cloud.yaml`](../../../docs/openapi-cloud.yaml).

## workflow

| Command | Method | Path |
|---------|--------|------|
| `prompt-submit` | POST | `/api/prompt` |
| `prompt-get` | GET | `/api/prompt` |
| `templates-get` | GET | `/api/workflow_templates` |
| `global-subgraphs-list` | GET | `/api/global_subgraphs` |
| `global-subgraphs-get ID` | GET | `/api/global_subgraphs/{id}` |

## job

| Command | Method | Path |
|---------|--------|------|
| `history-manage` | POST | `/api/history` |
| `history-v2-list` | GET | `/api/history_v2` |
| `history-v2-get PROMPT_ID` | GET | `/api/history_v2/{prompt_id}` |
| `jobs-list` | GET | `/api/jobs` |
| `jobs-get JOB_ID` | GET | `/api/jobs/{job_id}` |
| `queue-get` | GET | `/api/queue` |
| `queue-manage` | POST | `/api/queue` |
| `interrupt` | POST | `/api/interrupt` |
| `job-status JOB_ID` | GET | `/api/job/{job_id}/status` |

## asset

| Command | Method | Path |
|---------|--------|------|
| `list` | GET | `/api/assets` |
| `upload-multipart` | POST | `/api/assets` |
| `upload-json` | POST | `/api/assets` |
| `from-hash` | POST | `/api/assets/from-hash` |
| `remote-metadata` | GET | `/api/assets/remote-metadata` |
| `download` | POST | `/api/assets/download` |
| `get ID` | GET | `/api/assets/{id}` |
| `update ID` | PUT | `/api/assets/{id}` |
| `delete ID` | DELETE | `/api/assets/{id}` |
| `tags-add ID` | POST | `/api/assets/{id}/tags` |
| `tags-remove ID` | DELETE | `/api/assets/{id}/tags` |
| `tags-list` | GET | `/api/tags` |
| `tags-refine` | GET | `/api/assets/tags/refine` |
| `hash-exists HASH` | HEAD | `/api/assets/hash/{hash}` |

## file

| Command | Method | Path |
|---------|--------|------|
| `view` | GET | `/api/view` |
| `mask-layers` | GET | `/api/files/mask-layers` |
| `upload-image` | POST | `/api/upload/image` |
| `upload-mask` | POST | `/api/upload/mask` |

## model

| Command | Method | Path |
|---------|--------|------|
| `folders` | GET | `/api/experiment/models` |
| `list FOLDER` | GET | `/api/experiment/models/{folder}` |
| `preview FOLDER INDEX FILENAME` | GET | `/api/experiment/models/preview/{folder}/{path_index}/{filename}` |

## node

| Command | Method | Path |
|---------|--------|------|
| `object-info` | GET | `/api/object_info` |
| `features` | GET | `/api/features` |

## user

| Command | Method | Path |
|---------|--------|------|
| `me` | GET | `/api/user` |
| `userdata-list` | GET | `/api/userdata` |
| `userdata-get PATH` | GET | `/api/userdata/{file}` |
| `userdata-upload PATH` | POST | `/api/userdata/{file}` |
| `userdata-delete PATH` | DELETE | `/api/userdata/{file}` |

## system

| Command | Method | Path |
|---------|--------|------|
| `stats` | GET | `/api/system_stats` |
