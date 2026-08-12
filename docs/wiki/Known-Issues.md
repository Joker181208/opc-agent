# 已知问题

按严重程度分级。状态：🔴 未修复 · 🟢 已修复（阶段 0）· 🟡 计划后续阶段。

## 🔴 严重（安全/正确性）

| # | 问题 | 位置 | 状态 | 计划阶段 |
|---|------|------|------|----------|
| S1 | 路径穿越：`knowledge.py` list/read 直接拼用户 path，可 `../` 逃逸 | `api/v1/knowledge.py` | 🟢 阶段0 | - |
| S2 | 路径穿越：`ads.py` 上传用 `file.filename` 直接拼路径 | `api/v1/ads.py` | 🟢 阶段0 | - |
| S3 | `reports.py` 返回 `({...}, 404)` 元组，FastAPI 当 200 返回 | `api/v1/reports.py` | 🟢 阶段0 | - |
| S4 | `skills.py` `/skills/{id}` 遮蔽 `/skills/logs`，日志接口不可达 | `api/v1/skills.py` | 🟢 阶段0 | - |
| S5 | 对话无多轮上下文，只传当前一条消息，多轮失忆 | `api/v1/chat.py`、`api/websocket.py` | 🟢 阶段1 | - |
| S6 | `errors.py` 用 `Optional` 未导入，引用即 NameError | `utils/errors.py` | 🟢 阶段0 | - |

## 🟠 重要（功能缺失/不一致）

| # | 问题 | 位置 | 状态 | 计划阶段 |
|---|------|------|------|----------|
| I1 | `useKnowledge` 是死开关，知识库检索本身是桩 | chat/content/knowledge | 🟢 阶段2 | - |
| I2 | 内容模板缺 `xiaohongshu_script`、`douyin_caption`，选这两组合抛错 | `modules/content/templates.py` | 🟢 阶段1 | - |
| I3 | 前端 `api.upload` 强设 `application/json` 破坏 FormData | `services/api.ts` | 🟢 阶段0 | - |
| I4 | `ReportsPage.tsx` 未使用 `Download` 导入阻断 build | `modules/reports/ReportsPage.tsx` | 🟢 阶段0 | - |
| I5 | `SettingsPage.tsx` 未使用 `SettingsIcon` 导入阻断 build | `modules/settings/SettingsPage.tsx` | 🟢 阶段0 | - |
| I6 | 缺 `vite-env.d.ts`，`import.meta.env` 无类型 | `frontend/src/` | 🟢 阶段0 | - |
| I7 | `_parse_variants` 用 `if "." in line[:5]` 误切含小数点行 | `modules/content/generator.py` | 🟢 阶段1 | - |
| I8 | agent/skill id 不一致（snake_case vs kebab-case，第三项名字不同） | `config/agents.yaml` vs `skills/` | 🟢 阶段2 | - |
| I9 | `config.yaml` `vault.path: ./vault` 与实际 `backend/vault/` 错位 | `config/config.yaml` | 🟢 阶段1 | - |
| I10 | `models.yaml` `defaultModel` 与实际启用的 DeepSeek 不一致 | `config/models.yaml` | 🟢 阶段1 | - |
| I11 | 前端 `api.ts`（绝对地址）与页面（相对 `/api`）脱节，`api` 对象无人用 | `services/api.ts` + 各页面 | 🔴 | 阶段 4 |
| I12 | `types/index.ts` 共享类型未被使用，页面重定义且大小写不一 | `types/index.ts` + 各页面 | 🔴 | 阶段 4 |
| I13 | `mcp.py` `call_tool` 的 `args: dict` 未 `Body()` 绑定 | `api/v1/mcp.py` | 🔴 | 远期 |

## 🟡 一般（健壮性/工程）

| # | 问题 | 位置 | 状态 | 计划阶段 |
|---|------|------|------|----------|
| G1 | `get_sessions` 全表扫描消息去重，不可扩展 | `api/v1/chat.py` | 🟢 阶段1 | - |
| G2 | 流式 LLM 把错误当正文 yield，前端无法区分 | `core/llm/client.py` | 🟢 阶段1 | - |
| G3 | `setup.sh` 缺 `set -e`，`setup.bat` 无 `%~dp0` 锚定 | `scripts/` | 🟢 阶段4 | - |
| G4 | `start.*` 不校验 venv 是否存在 | `scripts/` | 🟢 阶段4 | - |
| G5 | 死依赖：zustand/react-hook-form/zod/recharts/marked | `frontend/package.json` | 🟢 阶段4 | - |
| G6 | `validate_api_key` 对 anthropic 仅查长度，未校验 `sk-ant-` 前缀 | `utils/validators.py` | 🟢 阶段4 | - |
| G7 | `database.py` 用已废弃的 `declarative_base` | `models/database.py` | 🟢 阶段4 | - |
| G8 | `alembic` 已声明依赖但未配置迁移 | `requirements.txt` | 🔴 | 阶段 4 |
| G9 | React-query Provider 仅挂载，页面用原生 fetch | `App.tsx` + 各页面 | 🔴 | 阶段 4 |
| G10 | `rate` 接口未校验 1-5 范围 | `api/v1/content.py`、`modules/content/service.py` | 🟢 阶段1 | - |
| G11 | SettingsPage 输入框不从已读配置回填 | `modules/settings/SettingsPage.tsx` | 🟢 阶段3 | - |
| G12 | SettingsPage `handleSave` 是桩，不发请求 | `modules/settings/SettingsPage.tsx` | 🟢 阶段3 | - |
| G13 | 未 `git init`，无版本管理 | 仓库根 | 🟢 阶段4 | - |
| G14 | 上传文件未解析入库，`AdsData` 表无写入路径 | `api/v1/ads.py` | 🟢 阶段3 | - |

---

*最后更新：2026-08-11（阶段 1 更新）*
