# comfy-cloud-cli

**语言：** [English](README.md) · 简体中文（本页）

`comfycloud` 是一个基于 Typer 的小型命令行工具，对照官方 OpenAPI（[`openapi-cloud.yaml`](https://docs.comfy.org/openapi-cloud.yaml)）封装 **Comfy Cloud HTTP API**。默认输出 **JSON 信封**，便于 Cursor、OpenClaw、Codex 等 Agent 解析。

**范围：** 仅实现 OpenAPI 中的 HTTP 端点（**不包含** WebSocket `/ws`）。  
**默认 Base URL：** `https://cloud.comfy.org`（可用 `--base-url` 或环境变量 `COMFY_CLOUD_BASE_URL` 覆盖）。

## Comfy Cloud：免费档与 API 访问（事实说明）

以下内容依据 **Comfy 公开发布的文档** 以及 **线上 API 的实际返回**（政策与条款可能变更，请以链接页面为准）。

1. **Cloud API 文档中的订阅表述** — 官方文档写明：**通过 Comfy Cloud API 运行工作流需要有效的 Comfy Cloud 订阅**，并引导查阅定价：[Cloud API Overview](https://docs.comfy.org/development/cloud/overview)、[Cloud API Reference](https://docs.comfy.org/development/cloud/api-reference)（两处均有类似「Subscription Required」的说明）。

2. **定价页上的 $0「Free」档** — 公开定价页面列出 **Free** 档位（$0/月）、每月赠送积分及入口：[Comfy Cloud Pricing](https://www.comfy.org/cloud/pricing)。

3. **免费档的产品定位（官方公告）** — 公告描述 **每月免费积分**、**Google 登录**、**无需绑卡** 等，面向在 **托管产品（网页）** 内使用模板与工作流：[Free Tier Arrives in Comfy Cloud](https://blog.comfy.org/p/free-tier-arrives-in-comfy-cloud)。

4. **Free 档上 `X-API-Key` 可能被拒绝（实测）** — API 可返回 **HTTP 403**，JSON 中常见 **`API key authentication is not available for free tier accounts`**。这是 **服务端产品策略**：该档位 **不提供 API Key 鉴权**，并不等价于「密钥格式错误」（后者更常表现为 **401**）。

5. **文档中的程序化访问仍以 API Key 为主** — Cloud REST 文档使用 **`X-API-Key`**。官方 WebSocket 实时进度示例同样把 **API Key** 放在查询参数 **`token=`** 中，**并非**「免费档可无 API Key 自动化」的另一条官方通道：[Cloud API Reference](https://docs.comfy.org/development/cloud/api-reference)。

6. **本仓库做什么 / 不做什么** — `comfycloud` 面向 **文档化的 HTTP 接口 + `X-API-Key`**。**不会**模拟你在 [cloud.comfy.org](https://cloud.comfy.org/) 浏览器里登录后的会话。

7. **与本地自建 ComfyUI 不是一回事** — 开源 **ComfyUI** 可在本机或你自管的基础设施上运行；这与调用 **Comfy Cloud 托管** 的 `cloud.comfy.org` API 及其计费/鉴权规则是 **不同部署形态**。

## 安装

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"   # 不需要跑测试时可省略 [dev]
```

## 鉴权

在 [platform.comfy.org/profile/api-keys](https://platform.comfy.org/profile/api-keys) 创建 API Key。

**方式 A — `.env` 文件（本地推荐）：**

```bash
cp .env.example .env
# 编辑 `.env`，设置 COMFY_API_KEY=...（`.env` 已在 .gitignore 中，勿提交仓库）
comfycloud user me
```

`comfycloud` 入口会在启动时通过 [python-dotenv](https://github.com/theskumar/python-dotenv) 从当前目录或上级目录加载 `.env`。已在 shell 里导出的同名变量 **不会被** `.env` 覆盖。

**账户档位：** **Free** 档下使用 `X-API-Key` 经常得到 **403**（`API key authentication is not available for free tier accounts`）。使用本 CLI 需要 **已开通 API Key 的付费档**；或在 Free 档下使用 **网页端** Comfy Cloud。更完整说明见上文 **「Comfy Cloud：免费档与 API 访问（事实说明）」**。账户与账单：[platform.comfy.org](https://platform.comfy.org/)。

**方式 B — Shell 或命令行：**

```bash
export COMFY_API_KEY="你的密钥"
# 或每次传入：
comfycloud --api-key "$COMFY_API_KEY" user me
```

## 全局参数

| 参数 | 作用 |
|------|------|
| `--api-key` | `X-API-Key`（环境变量：`COMFY_API_KEY`） |
| `--base-url` | API 根地址（环境变量：`COMFY_CLOUD_BASE_URL`） |
| `--timeout` | HTTP 超时秒数（默认 120） |
| `--max-retries` | 对 429 / 5xx 的重试次数（默认 4，不含首次请求） |
| `--raw` | 直接输出原始响应体（不包 JSON 信封） |
| `--verbose` | 在 JSON 信封中附加调试字段 |

**说明：** HTTP 客户端使用 `trust_env=False`，因此不会读取系统代理环境变量，也就不会因缺少可选依赖 `socksio` 而报错。若你需要代理支持，请在本地扩展客户端或提 issue。

## 故障排除

| 现象 | 可能原因 |
|------|----------|
| `403` + `API key authentication is not available for free tier accounts` | **Free** 档产品策略：**不提供 `X-API-Key` 访问**。请用 **网页 UI**，或 **升级** 以启用 API Key。详见上文事实说明。 |
| `401` / 密钥无效 | 密钥错误或已吊销；到 [API keys](https://platform.comfy.org/profile/api-keys) 重新创建。 |
| 退出码 `3` | 网络 / TLS / DNS 问题；检查到 `https://cloud.comfy.org` 的连通性。 |

## JSON 信封

成功时：

```json
{
  "ok": true,
  "status_code": 200,
  "headers": { "content-type": "application/json" },
  "data": { }
}
```

失败时：

```json
{
  "ok": false,
  "status_code": 401,
  "headers": { },
  "error": { "code": "...", "message": "..." }
}
```

二进制响应（例如预览图）在默认模式下会以元数据 + Base64 放在 `data` 中；使用 `--raw` 则原样输出。

退出码：`0` 成功，`1` HTTP 错误响应，`2` 用法错误，`3` 网络错误。

## 命令映射（OpenAPI → CLI）

### workflow

| HTTP | Path | 命令 |
|------|------|------|
| POST | `/api/prompt` | `comfycloud workflow prompt-submit --body-file workflow.json` |
| GET | `/api/prompt` | `comfycloud workflow prompt-get` |
| GET | `/api/workflow_templates` | `comfycloud workflow templates-get` |
| GET | `/api/global_subgraphs` | `comfycloud workflow global-subgraphs-list` |
| GET | `/api/global_subgraphs/{id}` | `comfycloud workflow global-subgraphs-get SUBGRAPH_ID` |

### job

| HTTP | Path | 命令 |
|------|------|------|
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

| HTTP | Path | 命令 |
|------|------|------|
| GET | `/api/assets` | `comfycloud asset list [--include-tags t1,t2] ...` |
| POST | `/api/assets`（multipart） | `comfycloud asset upload-multipart --file ./x.png [--tags output,temp]` |
| POST | `/api/assets`（JSON） | `comfycloud asset upload-json --body-file url-import.json` |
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

| HTTP | Path | 命令 |
|------|------|------|
| GET | `/api/view` | `comfycloud file view --filename NAME [--type output] ...` |
| GET | `/api/files/mask-layers` | `comfycloud file mask-layers --filename HASH.png` |
| POST | `/api/upload/image` | `comfycloud file upload-image --image ./a.png` |
| POST | `/api/upload/mask` | `comfycloud file upload-mask --image m.png --original-ref '{...json...}'` |

### model（实验性）

| HTTP | Path | 命令 |
|------|------|------|
| GET | `/api/experiment/models` | `comfycloud model folders` |
| GET | `/api/experiment/models/{folder}` | `comfycloud model list checkpoints` |
| GET | `/api/experiment/models/preview/...` | `comfycloud model preview FOLDER INDEX FILENAME` |

### node

| HTTP | Path | 命令 |
|------|------|------|
| GET | `/api/object_info` | `comfycloud node object-info` |
| GET | `/api/features` | `comfycloud node features` |

### user

| HTTP | Path | 命令 |
|------|------|------|
| GET | `/api/user` | `comfycloud user me` |
| GET | `/api/userdata` | `comfycloud user userdata-list --dir 'workflows/'` |
| GET | `/api/userdata/{file}` | `comfycloud user userdata-get 'workflows/foo.json'` |
| POST | `/api/userdata/{file}` | `comfycloud user userdata-upload 'workflows/foo.json' --body-file ./foo.json` |
| DELETE | `/api/userdata/{file}` | `comfycloud user userdata-delete 'workflows/foo.json'` |

### system

| HTTP | Path | 命令 |
|------|------|------|
| GET | `/api/system_stats` | `comfycloud system stats` |

## Agent 使用建议

1. `export COMFY_API_KEY=...`（不要把密钥写进日志）。
2. 只读探测：`comfycloud node object-info`、`comfycloud model folders`。
3. 提交任务：`comfycloud workflow prompt-submit --body-file graph.json`。
4. 跟踪执行：`comfycloud job job-status JOB_UUID`、`comfycloud job queue-get`。
5. 取结果 / 历史：`comfycloud job history-v2-get PROMPT_ID` 或 `comfycloud file view --filename ...`。

尽量使用 `--body-file`，少用行内 `--body`，以免 shell 转义出错。

## OpenAPI 一致性测试

仓库内包含 [`docs/openapi-cloud.yaml`](docs/openapi-cloud.yaml) 供离线测试。  
`pytest` 会校验该规范中的 HTTP 操作集合与 `comfy_cloud_cli.openapi_coverage` 中维护的集合完全一致。

## 参考链接

- [Comfy Cloud API overview](https://docs.comfy.org/development/cloud/overview)（订阅说明、Base URL、鉴权）
- [Comfy Cloud API reference](https://docs.comfy.org/development/cloud/api-reference)（示例、WebSocket `token`、HTTP 错误码）
- [Comfy Cloud Pricing](https://www.comfy.org/cloud/pricing)（Free 与付费档）
- [Free Tier Arrives in Comfy Cloud](https://blog.comfy.org/p/free-tier-arrives-in-comfy-cloud)（公告 / FAQ）
- [Get current prompt execution](https://docs.comfy.org/api-reference/cloud/workflow/get-information-about-current-prompt-execution)
- [Documentation index (llms.txt)](https://docs.comfy.org/llms.txt)

## Agent Skill

面向 Cursor / OpenClaw 的说明见 [`.cursor/skills/comfy-cloud-cli/SKILL.md`](.cursor/skills/comfy-cloud-cli/SKILL.md)。
