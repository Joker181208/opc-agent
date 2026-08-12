# 配置参考

## 环境变量（`backend/.env`）

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `API_HOST` | `0.0.0.0` | 后端监听地址 |
| `API_PORT` | `8000` | 后端端口 |
| `DEBUG` | `true` | 调试模式（SQLAlchemy echo） |
| `DATABASE_URL` | `sqlite:///./data/db/opc_agent.db` | 数据库连接 |
| `ANTHROPIC_API_KEY` | （空） | Claude，当前未启用 |
| `OPENAI_API_KEY` | （空） | OpenAI，当前未启用 |
| `DEEPSEEK_API_KEY` | （空） | DeepSeek，**当前唯一启用** |
| `OBSIDIAN_VAULT_PATH` | `./vault` | Obsidian Vault 路径 |
| `CHROMA_PERSIST_PATH` | `./data/chroma` | ChromaDB 持久化（未接入） |
| `UPLOAD_DIR` | `./data/uploads` | 上传目录 |
| `EXPORT_DIR` | `./data/exports` | 导出目录 |
| `MAX_UPLOAD_SIZE` | `52428800` | 上传上限 50MB |
| `CORS_ORIGINS_STR` | `http://localhost:5173,http://localhost:3000` | CORS 源（逗号分隔） |

> 相对路径均相对 `backend/` 目录解析（`settings.resolve_path` 锚定 `BASE_DIR`）。

## Settings 类

`backend/app/config.py` 的 `Settings(BaseSettings)`：
- 从 `.env` 加载
- `CORS_ORIGINS` property 从 `CORS_ORIGINS_STR` 拆分
- `BASE_DIR` 指向 `backend/`
- `resolve_path()` 相对路径 -> 绝对路径
- `ensure_dirs()` 启动时建 uploads / exports / chroma / db 父目录

## YAML 配置三件套（`config/`）

> ⚠️ 当前后端代码**未加载这三个 YAML**，它们是设计文档性质。阶段 2 接入 Agent 时会启用 `agents.yaml`。

### `config/config.yaml`

应用主配置：app 名称/版本/debug、llm 默认模型与 temperature、vault 路径与 auto_sync、database url。

> ⚠️ `vault.path: "./vault"` 与实际位置 `backend/vault/` 错位（仅因后端 cwd 在 `backend/` 才巧合可用）。阶段 1 修正。

### `config/models.yaml`

LLM 模型目录：
- `defaultModel: claude-3-5-sonnet-20241022`（⚠️ 与实际启用的 DeepSeek 不一致）
- `anthropic` 3 个模型（含 pricing）
- `openai` 2 个模型（无 pricing）

> ⚠️ 命名风格不一致：此处 `defaultModel`（camelCase），`config.yaml` 用 `default_model`（snake_case）。

### `config/agents.yaml`

3 个 Agent 角色定义：

| ID | 名称 | 模型 | 工具 |
|----|------|------|------|
| `content_creator` | 内容创作 Agent | sonnet-3.5 | content_generation, knowledge_retrieval |
| `ads_analyst` | 投流分析 Agent | sonnet-3.5 | data_query, knowledge_retrieval |
| `report_writer` | 报告撰写 Agent | sonnet-3.5 | knowledge_retrieval |

> ⚠️ ID 命名与 skills 目录不一致：
> - agents.yaml: `content_creator`（snake_case）
> - skills/: `content-creator`（kebab-case）
> - 第三个甚至名字不同：`report_writer` vs `report-generator`
> 阶段 2 统一为 kebab-case。

## Skills 定义（`skills/`）

每个 skill 一个目录 + `skill.yaml`，当前极简（仅 id/name/description/version/enabled）。

| 目录 | id | 名称 |
|------|----|------|
| `skills/content-creator/` | `content-creator` | 内容创作 |
| `skills/ads-analyst/` | `ads-analyst` | 投流分析 |
| `skills/report-generator/` | `report-generator` | 报告生成 |

> 无 systemPrompt / model / tools / inputs / outputs schema，真正逻辑在 `agents.yaml`。阶段 2 充实。

## Vault 结构（`backend/vault/`）

| 目录 | 用途 |
|------|------|
| `00-Projects/` | 项目/活动方案文档 |
| `01-Templates/` | 文案/报告模板（可存爆款文案供 AI 参考） |
| `02-SOPs/` | 工作流程文档（含示例：内容发布 6 步流程） |
| `03-Data/` | 历史数据归档 |
| `04-Learning/` | 学习资料、行业资讯 |

> 当前各目录只有 `README.md` 占位。`00/03/04` 是单行说明，`01/02` 有简单示例。阶段 2 配合知识库检索充实。

## 前端环境变量

`frontend/.env.local.example`（可选）：

```
VITE_API_BASE_URL=http://localhost:8000
```

> ⚠️ 页面实际用相对 `/api/...`（走 Vite proxy），此变量仅 `services/api.ts` 用。阶段 4 统一。

---

*最后更新：2026-08-11*
