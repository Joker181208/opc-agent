# 开发进度

> 本页跟踪分阶段路线图的执行情况。每完成一个阶段会更新此页与 [Changelog](./Changelog)。

## 路线图总览

| 阶段 | 名称 | 状态 | 完成日期 |
|------|------|------|----------|
| 0 | 紧急修复（安全 + build 阻断 + 路由错误） | ✅ 完成 | 2026-08-11 |
| 1 | 核心能力（多轮对话 + 内容模板 + 解析 + 流式错误） | ✅ 完成 | 2026-08-11 |
| 2 | 知识库 + Agent 编排 | ✅ 完成 | 2026-08-11 |
| 3 | 业务模块（投流分析 + 复盘报告 + 前端接通） | ✅ 完成 | 2026-08-12 |
| 4 | 工程化（git + 清理 + 测试 + 加固） | ✅ 完成 | 2026-08-12 |

图例：✅ 完成 · ⏳ 进行中/待开始 · ⏸ 暂停

---

## 阶段 0：紧急修复 ✅

**目标：** 让现有可用链路（对话、内容创作）无 bug、无安全洞、可编译。

| # | 任务 | 文件 | 状态 |
|---|------|------|------|
| 0.1 | 修复 knowledge.py 路径穿越 | `api/v1/knowledge.py` | ✅ |
| 0.2 | 修复 ads.py 上传路径穿越 + 接通日期过滤 | `api/v1/ads.py` | ✅ |
| 0.3 | 修复 reports.py 非法 404 返回 | `api/v1/reports.py` | ✅ |
| 0.4 | 修复 skills.py 路由顺序（logs 被 {id} 遮蔽） | `api/v1/skills.py` | ✅ |
| 0.5 | 修复 errors.py 缺失 Optional 导入 | `utils/errors.py` | ✅ |
| 0.6 | 修复前端 ReportsPage 未使用导入阻断 build | `modules/reports/ReportsPage.tsx` | ✅ |
| 0.7 | 修复前端 SettingsPage 未使用导入阻断 build | `modules/settings/SettingsPage.tsx` | ✅ |
| 0.8 | 修复前端 api.upload Content-Type 破坏上传 | `services/api.ts` | ✅ |
| 0.9 | 新建 vite-env.d.ts 补 import.meta.env 类型 | `src/vite-env.d.ts` | ✅ |

**验证：** 后端 5 文件 `py_compile` 通过 · 前端 `tsc --noEmit` 无错误。

详见 [Changelog - 阶段 0](./Changelog#阶段-0)。

---

## 阶段 1：核心能力 ✅

**目标：** 把对话/内容两条已可用链路打磨到位。

| # | 任务 | 涉及文件 | 状态 |
|---|------|----------|------|
| 1.1 | 对话加载历史上下文（chat.py + websocket.py 调 LLM 前拼历史 messages） | `api/v1/chat.py`、`api/websocket.py` | ✅ |
| 1.2 | 补全内容模板：`xiaohongshu_script`、`douyin_caption` | `modules/content/templates.py` | ✅ |
| 1.3 | 修复 `_parse_variants` 支持 `1.`/`1、`/`1)`/`（1）`/`-`/`*`/`•` 多格式 | `modules/content/generator.py` | ✅ |
| 1.4 | 流式错误信号化（`StreamChunk` + 独立 `type:"error"` 帧区分错误与正文） | `core/llm/client.py`、`api/websocket.py`、前端 `ChatPage.tsx` | ✅ |
| 1.5 | `get_sessions` 改 GROUP BY 子查询，避免全表扫描 | `api/v1/chat.py` | ✅ |
| 1.6 | `rate` 接口校验 1-5 范围（pydantic Field + service 防御） | `api/v1/content.py`、`modules/content/service.py` | ✅ |
| 1.7 | 修正 config.yaml vault 路径为 `./backend/vault` | `config/config.yaml` | ✅ |
| 1.8 | 修正 models.yaml defaultModel 指向 `deepseek-chat`，补 deepseek provider | `config/models.yaml` | ✅ |

**验证：** 后端全量 `py_compile` 通过 · 前端 `tsc --noEmit` 无错误 · YAML 语法校验通过。

详见 [Changelog - 阶段 1](./Changelog#阶段-1)。

---

## 阶段 2：知识库 + Agent 编排 ✅

**目标：** 落地项目核心特色--知识库检索与多角色 Agent。

| # | 任务 | 涉及文件 | 状态 |
|---|------|----------|------|
| 2.1 | 知识库检索：TF-IDF 向量化 vault 文档，实现 `/knowledge/search` | `core/knowledge/manager.py`、`api/v1/knowledge.py` | ✅ |
| 2.2 | 接通 `useKnowledge`（chat/content 调用前检索注入） | `api/v1/chat.py`、`api/websocket.py`、`modules/content/generator.py` | ✅ |
| 2.3 | Obsidian 同步 `/knowledge/sync` + `/knowledge/stats` | `api/v1/knowledge.py` | ✅ |
| 2.4 | Agent 注册表：加载 agents.yaml、注入 systemPrompt、挂载 tools | `core/agent/registry.py`、`core/agent/__init__.py` | ✅ |
| 2.5 | 统一 agent↔skill id 为 kebab-case，修正 agents.yaml | `config/agents.yaml` | ✅ |
| 2.6 | Skill 加载器：扫描 skills/ 目录，读取 skill.yaml | `core/skills/loader.py`、`core/skills/__init__.py`、`api/v1/skills.py` | ✅ |
| 2.7 | 前端 KnowledgePage / SkillsPage / ChatPage 接真实 API | `KnowledgePage.tsx`、`SkillsPage.tsx`、`ChatPage.tsx` | ✅ |
| 2.8 | 端到端验证：知识库检索 + Agent 对话 + WebSocket 流式 | 全链路 | ✅ |

**技术决策：** 放弃 ChromaDB 默认 ONNX embedding（onnxruntime 在 Windows DLL 加载失败）和 sentence-transformers（torch 过重），改用纯 Python 标准库实现 TF-IDF + 余弦相似度，字符级 bigram 分词适配中文，零外部依赖。

**验证：** 后端全量 `py_compile` + app 导入成功（41 路由）· 前端 `tsc --noEmit` 无错误 · 11 项 E2E 测试全绿（含知识库检索对比实验）。

详见 [Changelog - 阶段 2](./Changelog#阶段-2) 和下方端到端验证记录。

---

## 阶段 3：业务模块 ✅

**目标：** 投流分析与复盘报告端到端可用。

| # | 任务 | 涉及文件 | 状态 |
|---|------|----------|------|
| 3.1 | 投流 CSV/Excel 解析 -> 写入 AdsData | `modules/ads/service.py`、`api/v1/ads.py` | ✅ |
| 3.2 | 投流数据聚合 + LLM 优化建议（`/ads/analyze`） | `modules/ads/service.py` | ✅ |
| 3.3 | 投放计划生成（`/ads/plan`） | `modules/ads/service.py` | ✅ |
| 3.4 | 复盘报告：拉周期数据 -> LLM 生成 Markdown | `modules/reports/service.py`、`api/v1/reports.py` | ✅ |
| 3.5 | PPTX 导出（python-pptx） | `modules/reports/service.py` | ✅ |
| 3.6 | analytics summary/trends 接真实数据 | `api/v1/analytics.py` | ✅ |
| 3.7 | 前端 AdsPage / ReportsPage 接真实 API | `AdsPage.tsx`、`ReportsPage.tsx` | ✅ |
| 3.8 | SettingsPage 保存接 `/config` + 输入框回填 | `SettingsPage.tsx` | ✅ |
| 3.9 | 端到端验证 + 浏览器演示 | 全链路 | ✅ |

**验证：** 后端 `py_compile` + app 导入成功（41 路由）· 前端 `tsc --noEmit` 无错误 · 投流上传 7 行解析入库 · LLM 建议/计划/报告质量实测 · PPTX 6 页生成有效 · 浏览器实测投流+报告页面。

---

## 阶段 4：工程化 ✅

**目标：** 生产就绪。

| # | 任务 | 涉及文件 | 状态 |
|---|------|----------|------|
| 4.1 | `git init` + 提交基线 + .gitignore 校验 | 全仓库 | ✅ |
| 4.2 | 清理前端死依赖（zustand/react-hook-form/zod/recharts/marked） | `frontend/package.json` | ✅ |
| 4.3 | 统一 `api.ts` 为相对路径（走 Vite proxy） | `services/api.ts` | ✅ |
| 4.4 | scripts 加固（set -e / venv 校验） | `scripts/setup.sh`、`scripts/start.sh` | ✅ |
| 4.5 | `validate_api_key` anthropic 补 `sk-ant-` 前缀校验 | `utils/validators.py` | ✅ |
| 4.6 | database.py 换 `sqlalchemy.orm.declarative_base` | `models/database.py` | ✅ |
| 4.7 | 基础测试（pytest 44 个测试覆盖 4 模块） | `tests/` | ✅ |
| 4.8 | 端到端回归验证 | 全链路 | ✅ |

**验证：** pytest 44 passed (0.56s) · 前端 tsc 无错误 · 后端健康检查 + API 代理 + Agents 链路全通。

---

## 决策记录

- **2026-08-11** LLM 仅用 DeepSeek（用户确认），不引入 Claude/OpenAI key。
- **2026-08-11** 采用逐项确认的交付方式。
- **2026-08-11** 阶段 0 先行，修复安全洞与 build 阻断。
- **2026-08-11** 阶段 1 完成，对话/内容链路打磨到位。
- **2026-08-11** 端到端验证通过：修复 main.py WebSocket 注册（原为 echo 桩覆盖真实实现），启动前后端服务，7 项 E2E 测试全绿。
- **2026-08-11** 阶段 2 完成：知识库 TF-IDF 检索 + Agent 编排 + Skill 加载器，放弃 onnxruntime/torch 改用纯标准库方案。
- **2026-08-11** 阶段 2 E2E 验证通过：知识库检索精确命中、Agent systemPrompt 注入生效、useKnowledge 对比实验显著。
- **2026-08-12** 阶段 3 完成：投流分析（CSV 解析入库/聚合/LLM 建议/投放计划）+ 复盘报告（LLM Markdown/PPTX）+ analytics 真实数据 + 前端接通。
- **2026-08-12** 阶段 3 E2E 验证通过：投流 7 行入库、LLM 建议精准、投放计划专业、周报含数据表格、PPTX 6 页有效。
- **2026-08-12** 阶段 4 完成：git 基线提交、死依赖清理、scripts 加固、pytest 44 测试、declarative_base 迁移。
- **2026-08-12** 全项目完成：阶段 0-4 全部通过，端到端回归验证全绿。

---

## 端到端验证记录（2026-08-11）

| # | 验证项 | 结果 | 证据 |
|---|--------|------|------|
| 1 | 后端启动，uvicorn 监听 8000 | ✅ | app 导入成功，39 路由注册 |
| 2 | 前端启动，vite 监听 5173 | ✅ | HTTP 200 |
| 3 | `GET /health` | ✅ | `{"status":"ok"}` |
| 4 | `GET /docs` Swagger | ✅ | HTTP 200 |
| 5 | 内容创作 `POST /content/generate` | ✅ | DeepSeek 返回 5 个小红书标题，变体解析正确，recordId 落库 |
| 6 | 智能对话多轮上下文 `POST /chat` | ✅ | 第 2 轮正确回忆第 1 轮的"小明"，证明历史拼入上下文 |
| 7 | WebSocket 流式 `/ws/chat` | ✅ | 31 个 chunk + done 帧，拼接出完整回复 |
| 8 | 数据库落库 | ✅ | 会话列表 GROUP BY 查询返回测试会话；内容历史返回测试记录 |
| 9 | 前端 API 代理 `5173/api -> 8000` | ✅ | 经代理访问 `/api/v1/content/history` 返回 200 + 数据 |

**验证中发现并修复的阻碍：**
- `main.py` 第 104 行有一个 echo 版 `chat_endpoint`，完全覆盖了 `websocket.py` 的真实流式实现（含历史上下文、错误信号化）。已改为从 `websocket.py` 导入并注册真实实现。

---

## 端到端验证记录 - 阶段 2（2026-08-11）

| # | 验证项 | 结果 | 证据 |
|---|--------|------|------|
| 1 | 后端启动，41 路由注册 | ✅ | app 导入成功（+2 新端点） |
| 2 | 知识库统计 `GET /knowledge/stats` | ✅ | 14 块 · 5 文件 · 76 词 |
| 3 | 知识库同步 `POST /knowledge/sync` | ✅ | indexed=14, files=5, errors=0 |
| 4 | 知识库检索 `POST /knowledge/search` | ✅ | 搜"内容发布流程"命中 SOPs 文档 score=1.0 |
| 5 | Agent 列表 `GET /chat/agents` | ✅ | 4 个 Agent（content-creator/ads-analyst/report-generator/general-assistant） |
| 6 | Skill 列表 `GET /skills` | ✅ | 3 个 Skill，从 skill.yaml 读取真实元数据 |
| 7 | Agent 对话（无知识库）`POST /chat` | ✅ | content-actor 自称"新媒体内容创作助手"，systemPrompt 生效 |
| 8 | Agent 对话（开启知识库）vs 关闭 对比 | ✅ | 开启：精确引用 vault 6 步流程；关闭：LLM 自行编造泛泛内容 |
| 9 | WebSocket 流式 + Agent systemPrompt | ✅ | ads-analyst 角色 28 chunk + done，自称"投流数据分析专家" |
| 10 | 前端代理（4 新端点全通） | ✅ | /chat/agents、/knowledge/stats、/knowledge/sync、/skills 经 5173 代理均 200 |
| 11 | 后端日志无错误 | ✅ | 全程无 error/exception/traceback |

**关键对比实验（#8）：**
- 同一问题"内容发布流程是什么"，同一 agent（content-creator）
- `useKnowledge=true`：回复精确引用 vault 中 `02-SOPs/README.md` 的 6 步流程（选题确定->文案撰写->...->数据追踪）
- `useKnowledge=false`：回复是 LLM 自行编造的泛泛内容，与 vault 文档无关
- 证明知识库检索 -> 注入 system prompt -> LLM 引用全链路打通

---

## 端到端验证记录 - 阶段 3（2026-08-12）

| # | 验证项 | 结果 | 证据 |
|---|--------|------|------|
| 1 | 投流 CSV 上传解析入库 `POST /ads/upload` | ✅ | 7 行全部入库，0 跳过，0 错误 |
| 2 | 投流数据查询 `GET /ads/data` | ✅ | 日期/计划/指标全部正确 |
| 3 | 聚合分析 `POST /ads/analyze` | ✅ | 消耗 2381.45、曝光 105300、转化 321、CTR 5.56% |
| 4 | LLM 优化建议 | ✅ | 5 条建议，精准指出"爆款笔记推广"转化率 14.97% 最优、建议砍掉高成本计划 |
| 5 | 投放计划 `POST /ads/plan` | ✅ | LLM 生成完整计划书（预算分配表格、人群定向、素材策略、风险应对） |
| 6 | 复盘报告 Markdown | ✅ | LLM 基于真实数据生成周报（数据表格、亮点/不足、问题诊断、下周计划） |
| 7 | PPTX 导出 | ✅ | 生成 6 页有效 PPTX（标题/数据概览/亮点/问题/计划） |
| 8 | 报告历史 `GET /reports/history` | ✅ | 2 条记录，含 PPTX 下载路径 |
| 9 | analytics summary/trends | ✅ | summary 真实数据；trends 7 天序列正确 |
| 10 | 浏览器实测投流页 | ✅ | 投放计划完整展示 |
| 11 | 浏览器实测报告页 | ✅ | 周报完整生成 + PPTX 下载链接 |

**验证中发现的问题：**
- 无后端错误。唯一小坑：浏览器 `getByRole("button", {name:"生成报告"})` 匹配超时，改用 `locator("button:has-text('生成报告')")` 成功（React 图标+文本导致 role name 匹配差异）。

---

*最后更新：2026-08-12（阶段 4 完成，全项目完成）*
