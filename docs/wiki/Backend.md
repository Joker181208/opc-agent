# 后端文档

## 入口

`backend/main.py`

- 创建 FastAPI 应用，注册 lifespan（初始化目录 + 数据库）
- CORS 中间件（源来自 `settings.CORS_ORIGINS`）
- 挂载 `/exports` 静态文件
- 健康检查 `GET /health`
- 注册 9 个 v1 路由 + 1 个 WebSocket
- `python main.py` 启动 uvicorn（host/port/reload 来自配置）

## API 路由清单

所有路由前缀 `/api/v1`（WebSocket 例外）。

| 模块 | 文件 | 方法 & 路径 | 状态 | 说明 |
|------|------|------------|------|------|
| 配置 | `v1/config.py` | `GET /config` | ✅ | 返回全部配置 + env 标志 |
| | | `POST /config` | ✅ | upsert 单条配置 |
| | | `GET /config/{key}` | ✅ | 取单条 |
| | | `DELETE /config/{key}` | ✅ | 删除单条 |
| | | `POST /config/test-api-key` | ⚠️ | 仅格式校验，不测连通性 |
| 聊天 | `v1/chat.py` | `GET /chat/sessions` | ✅ | 会话列表（⚠️ 全表扫描去重） |
| | | `GET /chat/sessions/{id}` | ✅ | 会话消息 |
| | | `DELETE /chat/sessions/{id}` | ✅ | 删除会话 |
| | | `POST /chat` | ⚠️ | 单轮响应（未加载历史上下文） |
| 内容 | `v1/content.py` | `POST /content/generate` | ✅ | 生成内容 |
| | | `GET /content/history` | ✅ | 分页历史 |
| | | `DELETE /content/history/{id}` | ✅ | 删除记录 |
| | | `POST /content/history/{id}/rate` | ⚠️ | 评分，未校验 1-5 范围 |
| 投流 | `v1/ads.py` | `POST /ads/upload` | ✅ | 文件上传（阶段0已加固） |
| | | `GET /ads/data` | ✅ | 列表（阶段0已接通日期过滤） |
| | | `POST /ads/analyze` | ❌ | 桩，返回"开发中" |
| | | `POST /ads/plan` | ❌ | 桩，回显参数 |
| 分析 | `v1/analytics.py` | `GET /analytics/summary` | ❌ | 桩，返回 0 |
| | | `GET /analytics/trends` | ❌ | 桩，返回空数组 |
| 报告 | `v1/reports.py` | `POST /reports/generate` | ❌ | 桩，写模板占位 Markdown |
| | | `GET /reports/history` | ✅ | 报告列表 |
| | | `GET /reports/{id}` | ✅ | 单条（阶段0已修 404） |
| 知识库 | `v1/knowledge.py` | `GET /knowledge/files` | ✅ | 文件列表（阶段0已加固） |
| | | `GET /knowledge/read` | ✅ | 读文件（阶段0已加固） |
| | | `POST /knowledge/search` | ❌ | 桩，返回空 |
| | | `POST /knowledge/sync` | ❌ | 桩，返回"开发中" |
| Skills | `v1/skills.py` | `GET /skills` | ✅ | 扫描 skills 目录 |
| | | `GET /skills/logs` | ✅ | 桩（阶段0已修路由顺序） |
| | | `GET /skills/{skill_id}` | ❌ | 桩，仅回显 id |
| MCP | `v1/mcp.py` | `GET /mcp/servers` | ❌ | 桩 |
| | | `GET /mcp/servers/{id}/tools` | ❌ | 桩 |
| | | `POST /mcp/servers/{id}/call` | ❌ | 桩（args 绑定有缺陷） |
| WebSocket | `api/websocket.py` | `WS /ws/chat` | ⚠️ | 流式聊天，单轮无上下文 |

## 数据模型

`backend/app/models/`，全部基于 SQLAlchemy，`init_db()` 自动建表。

| 模型 | 文件 | 表 | 关键字段 |
|------|------|----|----------|
| `ChatMessage` | `chat.py` | chat_messages | session_id, agent_role, message_type, content, metadata(JSON), created_at |
| `ContentHistory` | `content.py` | content_histories | platform, content_type, input_prompt, output_content, variants(JSON), rating, created_at |
| `AdsData` | `ads.py` | ads_data | platform, data_date, plan_name, spend, impressions, clicks, conversions, ctr, cpc, cpm, roi, raw_data(JSON) |
| `ReportHistory` | `reports.py` | report_histories | report_type, start_date, end_date, markdown_content, file_path, created_at |
| `AppConfig` | `config.py` | app_configs | key(unique), value(JSON), category, is_secret, updated_at |

约定：
- 所有模型有 `to_dict()`，输出 camelCase 供 API 使用
- `AppConfig.to_dict()` 对 `is_secret=True` 的 value 脱敏为 `"***"`
- `AdsData.to_dict()` 把 Decimal 转 float 避免 JSON 序列化问题
- `ChatMessage.metadata` 用 `JSON().with_variant(SQLiteJSON, "sqlite")` 适配 SQLite

`database.py`：
- `get_engine()` 自动建 `data/db` 目录，SQLite 设 `check_same_thread=False`
- ⚠️ 用了已废弃的 `sqlalchemy.ext.declarative.declarative_base`（功能正常，建议后续换 `sqlalchemy.orm.declarative_base`）

## LLM 客户端

`backend/app/core/llm/client.py`

当前唯一接入 **DeepSeek**（走 OpenAI 兼容 SDK）。

| 函数 | 说明 |
|------|------|
| `_get_deepseek_client()` | 读 `settings.DEEPSEEK_API_KEY`，未配置返回 None |
| `chat_completion(messages, model, temperature, max_tokens)` | 非流式，返回 str 或 None |
| `chat_completion_stream(...)` | 异步生成器，yield 文本片段 |

配置：
- `DEEPSEEK_BASE_URL = "https://api.deepseek.com"`
- `DEEPSEEK_CHAT_MODEL = "deepseek-chat"`

> ⚠️ 已知缺陷：流式路径在 key 缺失/异常时把错误信息当正文 yield，前端无法区分。阶段 1 修复。

## 业务模块

### `modules/content/`（已实现）

| 文件 | 职责 |
|------|------|
| `templates.py` | 6 个 Prompt 模板，`get_prompt(platform, content_type, topic)` 拼装 |
| `generator.py` | `ContentGenerator.generate()` 调 LLM + 解析变体 |
| `service.py` | `ContentService` 封装生成 + 持久化 + 历史 + 评分 |

模板覆盖矩阵（✅有 / ❌缺）：

| | idea | title | caption | script |
|---|---|---|---|---|
| 小红书 (xiaohongshu) | ✅ | ✅ | ✅ | ❌ |
| 抖音 (douyin) | ✅ | ✅ | ❌ | ✅ |

> ⚠️ `xiaohongshu_script` 和 `douyin_caption` 缺失，前端选这两组合时后端抛 `ValueError`。阶段 1 修复。

### `modules/ads/`、`modules/analytics/`、`modules/reports/`

均为空（只有 docstring）。虽有 `AdsData`/`ReportHistory` 模型且会建表，但无 service 层。阶段 3 实现。

## 核心层

| 目录 | 状态 | 说明 |
|------|------|------|
| `core/llm/` | ✅ | DeepSeek 客户端 |
| `core/agent/` | ❌ 空 | Agent 编排，项目核心特色，未实现（阶段 2） |
| `core/knowledge/` | ❌ 空 | 知识库检索，未实现（阶段 2） |
| `core/skills/` | ❌ 空 | Skills 执行器，未实现（阶段 2） |

## 工具

| 文件 | 函数 | 说明 |
|------|------|------|
| `utils/logger.py` | `get_logger(name, level)` | colorlog stdout，防重复 handler |
| `utils/validators.py` | `validate_api_key(key, provider)` | anthropic 仅查长度；openai/deepseek 查 `sk-` 前缀 |
| | `validate_vault_path(path)` | 校验存在且是目录 |
| | `validate_file_extension(filename, exts)` | 扩展名白名单 |
| | `sanitize_filename(filename)` | 替换非法字符，截断 200 |
| | `is_valid_date(date_str)` | YYYY-MM-DD |
| `utils/errors.py` | 异常类层级 + HTTP 错误工厂 | 阶段0已修 `Optional` 导入 |

## 依赖注入

`app/dependencies.py` 提供 `get_db()` 生成器，路由用 `Depends(get_db)` 获取 Session。

---

*最后更新：2026-08-11*
