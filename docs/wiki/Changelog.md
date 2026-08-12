# 更新日志

> 按阶段记录变更明细。最新在前。

---

## 阶段 0 — 紧急修复 <a id="阶段-0"></a>

**日期：** 2026-08-11
**目标：** 让现有可用链路无 bug、无安全洞、可编译。

### 安全修复

- **`backend/app/api/v1/knowledge.py`** — 修复路径穿越漏洞
  - 新增 `_resolve_vault_path()` 辅助函数：`.resolve()` 归一化 + 边界校验，越界 `raise HTTPException(403)`
  - `list_files` / `read_file` 均改用该函数
  - `read_file` 增加：空 path 校验、必须普通文件、`UnicodeDecodeError` 单独捕获

- **`backend/app/api/v1/ads.py`** — 修复上传路径穿越 + 接通日期过滤
  - 上传用 `sanitize_filename()` 清理 + uuid 前缀存储，杜绝 `../` 逃逸和同名覆盖
  - 新增扩展名白名单（`.csv/.xlsx/.xls`）
  - `get_ads_data` 接通之前被忽略的 `startDate`/`endDate` SQL 过滤 + 日期格式校验

### 正确性修复

- **`backend/app/api/v1/reports.py`** — 修复非法 404
  - `get_report` 中 `return ({...}, 404)` 改为 `raise HTTPException(404, ...)`（原写法 FastAPI 当 200 返回元组）

- **`backend/app/api/v1/skills.py`** — 修复路由顺序
  - `/skills/logs` 提到 `/skills/{skill_id}` 之前，否则 `logs` 被当作 `skill_id` 拦截，日志接口不可达

- **`backend/app/utils/errors.py`** — 修复缺失导入
  - 补 `from typing import Optional`（`create_http_error` 签名用了 `Optional[str]` 但未导入，引用即 NameError）

### 前端修复

- **`frontend/src/modules/reports/ReportsPage.tsx`** — 删除未使用的 `Download` 导入
  - 在 `noUnusedLocals: true` 下会阻断 `tsc && vite build`

- **`frontend/src/modules/settings/SettingsPage.tsx`** — 删除未使用的 `SettingsIcon` 导入
  - 同类 build 阻断问题

- **`frontend/src/services/api.ts`** — 修复 upload Content-Type
  - `fetchApi` 检测到 `FormData` 时不设 Content-Type，让浏览器自动生成 multipart boundary
  - 附带修复：空响应（204/无 body）不再 `response.json()` 抛错；`post` 允许无 body

- **`frontend/src/vite-env.d.ts`** — 新建
  - `/// <reference types="vite/client" />`，补 `import.meta.env` 类型声明（缺失导致 `api.ts` 编译报错）

### 验证

- 后端 5 个改动文件 `py_compile` 全部通过
- 前端 `tsc --noEmit` 全项目无错误

### 未改动

- 投流分析 / 复盘报告 / Skills 详情 / MCP / Agent 编排仍是桩（属后续阶段）
- 对话多轮上下文、内容模板缺失项属阶段 1，未动
- config.yaml / models.yaml / agents.yaml 的不一致项属阶段 1/2，未动

---

## 阶段 1 - 核心能力 <a id="阶段-1"></a>

**日期：** 2026-08-11
**目标：** 把对话/内容两条已可用链路打磨到位。

### 多轮对话上下文

- **backend/app/api/v1/chat.py** - 新增 `_build_history_messages()`
  - 调 LLM 前从数据库加载该 session 的历史 user/assistant 消息（按时间正序），拼成 messages 结构
  - 限制最多回溯 `MAX_HISTORY_TURNS = 20` 条，防止上下文过长
  - `POST /chat` 改用该函数，实现真正的多轮对话
  - `GET /chat/sessions` 改为 GROUP BY 子查询取每个 session 最新消息，避免全表扫描去重

- **backend/app/api/websocket.py** - 流式对话复用 `_build_history_messages`，WebSocket 路径同样带上历史上下文

### 流式错误信号化

- **backend/app/core/llm/client.py** - 引入 `StreamChunk` 数据类
  - `chat_completion_stream` 不再 yield 裸字符串，改为 yield `StreamChunk(type, content)`
  - `type` 为 `content`（模型正文）或 `error`（key 缺失/调用异常）
  - 调用方可区分错误与正文，不再把错误信息当成模型回复展示
- **backend/app/core/llm/__init__.py** - 导出 `StreamChunk`
- **backend/app/api/websocket.py** - 适配 `StreamChunk`：error 帧独立发送，出错时不保存助手消息
- **frontend/src/modules/chat/ChatPage.tsx** - 升级为 WebSocket 流式 + 错误帧处理
  - 从 `POST /api/v1/chat`（非流式）改为 `ws://.../ws/chat` 流式，逐字显示
  - 处理 `chunk`/`done`/`error` 三种帧，错误以 ⚠️ 前缀展示
  - 复用 WebSocket 连接，自动滚动到底部
  - 修正输入框 className 笔误

### 内容模板补全

- **backend/app/modules/content/templates.py** - 新增 `xiaohongshu_script`、`douyin_caption` 两个模板
  - 至此 8 种平台×类型组合全覆盖，不再有抛 `ValueError` 的盲区

### 变体解析修复

- **backend/app/modules/content/generator.py** - 重写 `_parse_variants`
  - 用正则 `_LIST_PREFIX_RE` 替代脆弱的 `if "." in line[:5]` 字符串切片
  - 支持 `1.` / `1、` / `1)` / `（1）` / `-` / `*` / `•` 七种列表前缀，仅匹配行首
  - 不再误切标题内部的 `Dr.`、小数 `3.5` 等

### 评分校验

- **backend/app/api/v1/content.py** - `rate` 接口改用请求体模型 `RateRequest`，`rating: int = Field(..., ge=1, le=5)`
- **backend/app/modules/content/service.py** - `rate_record` 加防御性校验，非 1-5 抛 `ValueError`

### 配置修正

- **config/config.yaml** - `vault.path` 改为 `./backend/vault`；`llm.default_model` 改为 `deepseek-chat`
- **config/models.yaml** - `defaultModel` 改为 `deepseek-chat`，新增 `deepseek` provider，统一 snake_case

### 验证

- 后端全量 `py_compile` 通过（14 个文件）
- 前端 `tsc --noEmit` 无错误
- YAML 语法校验通过
- `_parse_variants` 正则用 9 行测试样例验证（含 `Dr.`、`3.5` 不误切）

### 未改动

- `useKnowledge` 仍是死开关（知识库检索未实现，阶段 2）
- 投流分析 / 复盘报告 / Skills / MCP / Agent 编排仍是桩（阶段 2/3）
- agents.yaml 的 id 命名不一致（阶段 2 统一）

---


## 阶段 2 - 知识库 + Agent 编排 <a id="阶段-2"></a>

**日期：** 2026-08-11
**目标：** 落地项目核心特色--知识库检索与多角色 Agent。

### 知识库检索（TF-IDF）

- **backend/app/core/knowledge/manager.py** - 新建，知识库管理器
  - 自实现 TF-IDF + 余弦相似度检索，纯 Python 标准库，零外部依赖
  - 字符级 bigram 分词适配中文（"小红书运营" -> ["小红","红书","书运","运营"]）
  - 文档分块：按段落 + 长度切分（CHUNK_SIZE=500，overlap=80）
  - `sync()` 全量同步 vault，`search()` 向量检索，`build_context()` 拼装注入文本
  - 索引持久化为 JSON（存于 CHROMA_PERSIST_PATH）
- **backend/app/core/knowledge/__init__.py** - 导出 `KnowledgeManager`、`knowledge_manager`

**技术决策：** ChromaDB 默认 ONNX embedding 在 Windows 下 onnxruntime DLL 加载失败（所有版本均不可用），sentence-transformers 依赖 torch 过重（GB 级），jieba 安装超时。最终选择纯标准库 TF-IDF 方案，对中文检索效果良好且零依赖。

### 知识库 API

- **backend/app/api/v1/knowledge.py** - search/sync/stats 从桩改为真实实现
  - `POST /knowledge/search`：请求体 `SearchRequest{query, limit}`，返回 `[{content, source, score}]`
  - `POST /knowledge/sync`：全量同步 vault，返回 `{indexed, files, errors}`
  - `GET /knowledge/stats`：返回 `{total_chunks, total_files, vocabulary}`

### Agent 编排

- **backend/app/core/agent/registry.py** - 新建，Agent 注册表
  - 从 `config/agents.yaml` 加载角色定义（id/name/description/systemPrompt/model/tools）
  - `get_agent()` 支持 snake_case 兼容 + 未知 agent 回退到 general-assistant
  - `build_messages()` 构建 LLM messages：system prompt + 历史 + (知识库上下文) + 当前消息
  - 当 agent 有 `knowledge-retrieval` tool 且 `use_knowledge=True` 时，检索知识库注入 system prompt
- **backend/app/core/agent/__init__.py** - 导出 `AgentRegistry`、`agent_registry`、`Agent`

### useKnowledge 接通

- **backend/app/api/v1/chat.py** - `POST /chat` 改用 `agent_registry.build_messages()`
  - 注入 agent systemPrompt（之前完全没注入）
  - `useKnowledge=True` 时检索知识库注入上下文
  - 新增 `GET /chat/agents` 端点，列出可用 Agent 角色
- **backend/app/api/websocket.py** - WebSocket 流式同样改用 `agent_registry.build_messages()`
  - 传 `agentRole` 和 `useKnowledge` 到消息构建
- **backend/app/modules/content/generator.py** - `use_knowledge=True` 时检索知识库注入 prompt

### Skill 加载器

- **backend/app/core/skills/loader.py** - 新建，扫描 skills/ 目录读取 skill.yaml
  - `Skill` dataclass：id/name/description/version/enabled/path
  - `list_skills()` / `get_skill()`
- **backend/app/core/skills/__init__.py** - 导出 `SkillLoader`、`skill_loader`、`Skill`
- **backend/app/api/v1/skills.py** - 改用 `skill_loader`，`get_skill` 返回真实元数据（404 if 不存在）

### 配置修正

- **config/agents.yaml** - 统一 id 为 kebab-case
  - `content_creator` -> `content-creator`，`ads_analyst` -> `ads-analyst`，`report_writer` -> `report-generator`
  - 新增 `general-assistant` 兜底角色
  - model 全部改为 `deepseek-chat`，tools 用 kebab-case（`knowledge-retrieval`/`data-query`）

### 前端接通

- **frontend/src/modules/knowledge/KnowledgePage.tsx** - 重写，接真实 API
  - 文件浏览（目录导航 + 文件内容查看 + 返回）
  - 搜索（`POST /knowledge/search`，展示结果+相关度+来源）
  - 同步按钮（`POST /knowledge/sync`）
  - 统计显示（`GET /knowledge/stats`）
- **frontend/src/modules/skills/SkillsPage.tsx** - 重写，从 `GET /skills` 加载真实数据
- **frontend/src/modules/chat/ChatPage.tsx** - 新增 Agent 选择器 + 知识库开关
  - 从 `GET /chat/agents` 加载 Agent 列表
  - 传 `agentRole` 和 `useKnowledge` 到 WebSocket

### 验证

- 后端全量 `py_compile` + app 导入成功（41 路由，+2 新端点）
- 前端 `tsc --noEmit` 无错误
- 11 项 E2E 测试全绿，含知识库 useKnowledge 对比实验（开启 vs 关闭回复差异显著）

### 未改动

- 投流分析 / 复盘报告仍是桩（阶段 3）
- MCP 仍是桩（远期）
- watchdog 文件监听同步未实现（当前为手动 sync，阶段 4 可选）

---

## 阶段 3 - 业务模块 <a id="阶段-3"></a>

**日期：** 2026-08-12
**目标：** 投流分析与复盘报告端到端可用。

### 投流分析

- **backend/app/modules/ads/service.py** - 新建，投流分析服务
  - `parse_and_store()`：CSV/Excel 解析入库
    - 中英文列名映射（日期/计划/消耗/曝光/点击/转化/CTR/CPC/CPM/ROI）
    - 自动编码检测（utf-8-sig/gbk/utf-8），支持 pandas 解析 Excel
    - 日期多种格式解析，数值清洗（去逗号/货币符号）
  - `aggregate()`：聚合统计（总消耗/曝光/点击/转化 + 按天/按计划聚合）
  - `generate_suggestions()`：基于聚合数据调 LLM 生成优化建议
  - `generate_plan()`：生成投放计划书
- **backend/app/api/v1/ads.py** - 重写，接通真实逻辑
  - `POST /ads/upload`：解析入库 + 返回 {rows, skipped, errors}
  - `POST /ads/analyze`：请求体模型，聚合 + LLM 建议
  - `POST /ads/plan`：请求体模型，生成投放计划

### 复盘报告

- **backend/app/modules/reports/service.py** - 新建，报告服务
  - `_collect_data()`：收集周期内投流 + 内容数据
  - `generate_markdown()`：数据汇总 + LLM 生成 Markdown 报告（LLM 失败时模板兜底）
  - `export_pptx()`：Markdown 按 ## 章节拆分 -> python-pptx 生成幻灯片
  - `save_record()`：持久化 ReportHistory
- **backend/app/api/v1/reports.py** - 重写
  - `POST /reports/generate`：校验类型/日期 -> 生成 Markdown -> 可选 PPTX -> 落库
  - `GET /reports/history`、`GET /reports/{id}`：保留真实查询

### 数据分析

- **backend/app/api/v1/analytics.py** - 从桩改为真实数据
  - `GET /analytics/summary`：投流 + 内容 + 对话数据概览（支持日期范围）
  - `GET /analytics/trends`：按天聚合趋势（支持 spend/impressions/clicks/conversions + 周期解析）

### 前端接通

- **frontend/src/modules/ads/AdsPage.tsx** - 重写
  - 文件上传（FormData）-> 解析结果提示 -> 自动分析
  - 数据概览卡片（消耗/曝光/点击/转化 + CTR/CPC/CPM/记录数）
  - 计划表现 TOP 列表、LLM 优化建议展示
  - 投放计划生成（预算 + 目标输入 -> LLM 计划展示）
- **frontend/src/modules/reports/ReportsPage.tsx** - 重写
  - 生成报告（类型/日期/格式选择 -> LLM Markdown 展示）
  - PPTX 下载链接、历史报告列表（含 PPTX 快捷下载）
- **frontend/src/modules/settings/SettingsPage.tsx** - 保存接 /config
  - 输入框从已存配置回填（API Keys + vault 路径）
  - 保存按钮逐项 POST /config（含 is_secret 标记）

### 验证

- 后端 `py_compile` + app 导入成功（41 路由）
- 前端 `tsc --noEmit` 无错误
- 投流 7 行 CSV 解析入库、聚合正确、LLM 建议精准
- 投放计划专业完整、周报含数据表格、PPTX 6 页有效
- 浏览器实测投流 + 报告页面

---

## 阶段 4 - 工程化 <a id="阶段-4"></a>

**日期：** 2026-08-12
**目标：** 生产就绪--版本管理、依赖清理、脚本加固、测试覆盖、代码质量。

### 版本管理

- **git init + 基线提交**：104 文件 11319 行，.gitignore 校验确认无敏感文件泄露
  - `.env`、`venv/`、`node_modules/`、`*.db`、`data/` 均被正确忽略

### 依赖清理

- **frontend/package.json** - 移除 5 个死依赖
  - `zustand`、`react-hook-form`、`zod`、`recharts`、`marked` 全项目无引用
  - tsc 验证移除后无编译错误

### 统一 API 调用

- **frontend/src/services/api.ts** - API_BASE 从绝对 `http://localhost:8000` 改为相对路径
  - 开发环境走 Vite proxy，生产环境走反向代理，更通用

### 脚本加固

- **scripts/setup.sh** - 加 `set -e`，任一步骤失败即中止
- **scripts/start.sh** - 加 `set -e` + venv/node_modules 存在性校验 + Windows venv 路径兼容

### 代码质量

- **backend/app/utils/validators.py** - `validate_api_key` anthropic 补 `sk-ant-` 前缀校验（原仅查长度）
- **backend/app/models/database.py** - `declarative_base` 从已废弃的 `sqlalchemy.ext.declarative` 换为 `sqlalchemy.orm`

### 测试

- **backend/tests/** - 新建，4 个测试模块 44 个测试
  - `test_validators.py`：API Key 校验、文件名清理、日期校验、扩展名校验（17 个）
  - `test_knowledge.py`：TF-IDF 分词、空查询/空索引处理（9 个）
  - `test_content.py`：8 模板覆盖、7 种编号格式解析、小数/缩写不误切（12 个）
  - `test_agent.py`：4 Agent 加载、kebab-case、snake_case 兼容、回退、systemPrompt 注入（7 个）
- **backend/requirements.txt** - 加 `pytest>=8.0.0`

### 验证

- pytest 44 passed (0.56s)
- 前端 tsc --noEmit 无错误
- 后端健康检查 + API 代理 + Agents 链路全通

---

## 抖音运营知识库（2026-08-12）

**目标：** 完善知识库，创建抖音运营知识专项管理区域，多来源求证确保知识真实。

### 内容

- **backend/vault/06-Douyin-Operation/** - 新建，6 篇结构化文档
  - `README.md`：目录索引 + 可信度分级标准（A 官方/B 多方交叉/C 单一/D 未证实）
  - `01-算法机制.md`：官方公开的算法原理（召回双塔模型/排序 Wide&Deep/多样性随机扰动），A 级
  - `02-账号健康分.md`：健康分 100 分制/违规恢复通道/治理成果，A/B 级
  - `03-电商规则.md`：技术服务费阶梯费率（2026-07-08 生效，多方交叉证实）+ 价格/误导售卖新规，A/B 级
  - `04-内容策略.md`：起号/内容方向 + **未证实传闻甄别清单**（"7天考核期"等归类 D 级勿采信）
  - `05-投放与变现.md`：千川全域推广/三步起号/变现路径，B 级
  - `06-行业趋势.md`：2026 生态趋势与监管背景，B/C 级

### 求证过程

- 6 轮 Web 搜索，覆盖算法/策略/政策/投放/误区/趋势
- 关键数据点交叉求证：
  - ✅ 技术服务费阶梯费率（2026-07-08）：亿邦动力、网经社、三易生活、TopMarketing 独立交叉证实
  - ✅ 算法透明化（95152.douyin.com）：央广网、中新网、中国日报、流媒体网等交叉
  - ✅ 账号健康分：抖音官方公告 + IT之家、界面新闻等
  - ⚠️ "7天考核期/收藏率权重最高"：**未获官方证实**，归类 D 级明确标注勿采信

### 验证

- 知识库同步：5 文件/14 块 -> 12 文件/139 块（+7 篇抖音文档 125 块）
- 检索测试：搜"技术服务费 阶梯费率"命中 03 篇（score 0.54）、搜"抖音推荐算法 双塔模型"命中 01 篇（score 0.46）
- 浏览器实测：知识库页显示 12 文件/139 块，抖音目录 7 个文件，检索结果带可信度标注

---

*最后更新：2026-08-12（抖音运营知识库已建立）*

