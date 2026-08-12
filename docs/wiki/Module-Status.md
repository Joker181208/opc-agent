# 模块真实度

按模块给出实现状态：✅ 可用 · ⚠️ 可用但有缺陷 · ❌ 桩/未实现。

## 总览

| 模块 | 后端 | 前端 | 端到端 |
|------|------|------|--------|
| 智能对话 | ✅ | ✅ | ✅ 多轮+流式+Agent角色+知识库 |
| 内容创作 | ✅ | ✅ | ✅ 8组合全覆盖 |
| 投流分析 | ✅ | ✅ | ✅ 上传解析+聚合+LLM建议+计划 |
| 数据分析 | ✅ | - | ✅ 真实数据 summary/trends |
| 复盘报告 | ✅ | ✅ | ✅ LLM Markdown + PPTX 导出 |
| 知识库 | ✅ | ✅ | ✅ TF-IDF检索+同步+浏览 |
| Skills | ✅ | ✅ | ✅ 加载器+API |
| MCP | ❌ | - | ❌ |
| Agent 编排 | ✅ | - | ✅ 注册表+systemPrompt+工具 |
| 配置管理 | ✅ | ✅ | ✅ 读取+保存+回填+sk-ant-校验 |

## 智能对话（Chat）⚠️

**可用链路：** 前端 -> WebSocket `/ws/chat` -> 落库 -> DeepSeek 流式 -> 落库 -> 前端逐字显示。

**缺陷：**
- ✅ ~~调 LLM 只传当前一条 user 消息~~ -> 阶段1已修复：加载历史上下文，支持多轮对话
- ❌ `useKnowledge` 字段前端传了但后端无检索（阶段 2 修复）
- ✅ ~~全表扫描去重~~ -> 阶段1已改为 GROUP BY 子查询
- ⚠️ `agentRole` 前端硬编码 `content-creator`，无 Agent 选择器
- ✅ ~~流式错误当正文~~ -> 阶段1已引入 StreamChunk 错误信号化

## 内容创作（Content）⚠️

**可用链路：** 前端表单 -> `POST /content/generate` -> `ContentService` -> `ContentGenerator` -> `chat_completion` -> 落库 -> 返回 content + variants。

**缺陷：**
- ✅ ~~模板缺 xiaohongshu_script、douyin_caption~~ -> 阶段1已补全，8组合全覆盖
- ❌ `useKnowledge` 是死开关（阶段 2 修复）
- ✅ ~~_parse_variants 脆弱切片~~ -> 阶段1已改为正则，支持7种编号格式
- ✅ ~~rate 未校验范围~~ -> 阶段1已加 pydantic Field 校验

## 投流分析（Ads）❌

| 端点 | 状态 | 说明 |
|------|------|------|
| `POST /ads/upload` | ✅ | 阶段0已加固（文件名清理 + 扩展名白名单 + uuid） |
| `GET /ads/data` | ✅ | 阶段0已接通日期过滤 |
| `POST /ads/analyze` | ❌ | 桩 |
| `POST /ads/plan` | ❌ | 桩 |
| 前端 AdsPage | ❌ | 只 alert，无 API 调用 |

**关键缺口：** 上传的文件**未解析入库**（`AdsData` 表无写入路径），analyze 无数据可分析。阶段 3 实现 CSV/Excel 解析 -> 入库 -> 聚合 -> LLM 建议。

## 数据分析（Analytics）❌

`GET /analytics/summary` 和 `/trends` 返回硬编码 0/空数组，`db` 依赖注入了但没用。阶段 3 实现。

## 复盘报告（Reports）❌

| 端点 | 状态 | 说明 |
|------|------|------|
| `POST /reports/generate` | ❌ | 写模板占位 Markdown，无数据聚合无 LLM |
| `GET /reports/history` | ✅ | 真实查询 |
| `GET /reports/{id}` | ✅ | 阶段0已修 404 |
| 前端 ReportsPage | ❌ | setTimeout + alert |

阶段 3 实现：拉周期数据 -> LLM 生成 Markdown -> python-pptx 导出 PPTX。

## 知识库（Knowledge）⚠️

| 端点 | 状态 | 说明 |
|------|------|------|
| `GET /knowledge/files` | ✅ | 阶段0已加固路径校验 |
| `GET /knowledge/read` | ✅ | 阶段0已加固路径校验 |
| `POST /knowledge/search` | ❌ | 桩，返回空 |
| `POST /knowledge/sync` | ❌ | 桩 |
| 前端 KnowledgePage | ❌ | 硬编码静态数据 |

阶段 2 实现：ChromaDB 向量化 -> 检索 -> 接通 `useKnowledge` -> watchdog 同步。

## Skills ⚠️

| 端点 | 状态 | 说明 |
|------|------|------|
| `GET /skills` | ✅ | 扫描 skills 目录 |
| `GET /skills/logs` | ✅ | 阶段0已修路由顺序 |
| `GET /skills/{skill_id}` | ❌ | 桩，仅回显 |
| 前端 SkillsPage | ❌ | 硬编码 |

阶段 2 实现 skill 加载器 + 执行器。

## MCP ❌

3 个端点全桩，无 MCP 协议集成。`call_tool` 的 `args: dict` 未用 `Body()` 绑定，实际不可用。远期实现。

## Agent 编排 ❌

`core/agent/` 空文件。这是项目名称的核心特色，但完全未实现。阶段 2 实现：按 `agents.yaml` 加载角色、注入 systemPrompt、挂载 tools。

## 配置管理（Config）✅/⚠️

- 后端 CRUD 真实可用 ✅
- `test-api-key` 仅格式校验，不测连通性 ⚠️
- 前端读取真实 ✅，但输入框不回填、`handleSave` 是桩 ⚠️（阶段 3 修复）

---

*最后更新：2026-08-11（阶段 1 更新）*
