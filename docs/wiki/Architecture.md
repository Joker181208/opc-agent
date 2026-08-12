# 项目架构

## 架构总览

```
┌─────────────────────────────────────────────────────────────┐
│                       浏览器 (用户)                          │
│                  http://localhost:5173                       │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / WebSocket
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  前端 (React + Vite)                         │
│  Tailwind CSS · React Router · React Query · Zustand        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Dashboard · Chat · Content · Ads · Reports          │   │
│  │  Knowledge · Skills · Settings                       │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────┘
                           │ /api/v1/*  (Vite proxy → :8000)
                           │ /ws/*       (Vite proxy → :8000)
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  后端 (FastAPI)                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  API 路由层 (app/api/v1)                              │   │
│  │  config · chat · content · ads · analytics           │   │
│  │  reports · knowledge · skills · mcp                  │   │
│  │  + WebSocket (/ws/chat)                              │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  业务模块层 (app/modules)                              │   │
│  │  content (✅) · ads (⏳) · analytics (⏳) · reports(⏳) │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  核心层 (app/core)                                     │   │
│  │  llm (✅ DeepSeek) · agent (⏳) · knowledge (⏳)       │   │
│  │  skills (⏳)                                          │   │
│  └──────────────────────────────────────────────────────┘   │
└──────┬───────────────┬───────────────┬──────────────────────┘
       │               │               │
       ▼               ▼               ▼
┌────────────┐  ┌────────────┐  ┌──────────────────┐
│  SQLite    │  │ DeepSeek   │  │  本地文件系统      │
│  (SQLAlchemy)│  │  API       │  │  vault/ uploads/ │
│             │  │            │  │  exports/ chroma/│
└────────────┘  └────────────┘  └──────────────────┘
```

## 技术栈

### 后端

| 依赖 | 版本 | 用途 |
|------|------|------|
| FastAPI | 0.109.0 | Web 框架 |
| uvicorn[standard] | 0.27.0 | ASGI 服务器 |
| SQLAlchemy | 2.0.25 | ORM |
| alembic | 1.13.1 | 数据库迁移（已声明，未使用） |
| pydantic | 2.5.3 | 数据校验 |
| pydantic-settings | 2.1.0 | 配置管理 |
| anthropic | 0.18.0 | Claude SDK（已声明，未启用） |
| openai | 1.8.0 | OpenAI 兼容接口（实际用于 DeepSeek） |
| httpx | 0.27.2 | HTTP 客户端 |
| chromadb | 1.5.9 | 向量数据库（已声明，未接入） |
| tiktoken | 0.5.2 | Token 计数 |
| pandas | 2.1.4 | 数据处理（投流分析用） |
| openpyxl | 3.1.2 | Excel 解析 |
| python-pptx | 0.6.23 | PPTX 报告生成 |
| matplotlib | 3.8.2 | 图表 |
| python-multipart | 0.0.6 | 文件上传 |
| python-dotenv | 1.0.0 | 环境变量 |
| pyyaml | 6.0.1 | YAML 配置 |
| watchdog | 3.0.0 | 文件监听（Obsidian 同步用） |
| colorlog | 6.8.0 | 彩色日志 |

### 前端

| 依赖 | 版本 | 用途 | 实际使用 |
|------|------|------|----------|
| react / react-dom | ^18.2 | UI 框架 | ✅ |
| react-router-dom | ^6.21 | 路由 | ✅ |
| @tanstack/react-query | ^5.17 | 服务端状态 | ⚠️ 仅挂载 Provider，页面用原生 fetch |
| zustand | ^4.4 | 客户端状态 | ❌ 未使用 |
| react-hook-form | ^7.49 | 表单 | ❌ 未使用 |
| zod | ^3.22 | 校验 | ❌ 未使用 |
| recharts | ^2.10 | 图表 | ❌ 未使用 |
| marked | ^12.0 | Markdown 渲染 | ❌ 未使用 |
| lucide-react | ^0.312 | 图标 | ✅ |
| vite | ^5.0 | 构建 | ✅ |
| typescript | ^5.3 | 类型 | ✅ |
| tailwindcss | ^3.4 | 样式 | ✅ |

## 目录结构

```
新媒体运营的Agent/
├── backend/                      # FastAPI 后端
│   ├── main.py                   # 入口，注册路由 + lifespan
│   ├── requirements.txt
│   ├── .env / .env.example
│   ├── app/
│   │   ├── config.py             # Settings (pydantic-settings)
│   │   ├── dependencies.py       # get_db 依赖注入
│   │   ├── api/
│   │   │   ├── websocket.py      # WS 流式聊天
│   │   │   └── v1/               # 9 个路由模块
│   │   ├── core/
│   │   │   ├── llm/              # DeepSeek 客户端 ✅
│   │   │   ├── agent/            # ⏳ 空
│   │   │   ├── knowledge/        # ⏳ 空
│   │   │   └── skills/           # ⏳ 空
│   │   ├── models/               # 6 个 SQLAlchemy 模型
│   │   ├── modules/
│   │   │   ├── content/          # ✅ generator + service + templates
│   │   │   ├── ads/              # ⏳ 空
│   │   │   ├── analytics/        # ⏳ 空
│   │   │   └── reports/          # ⏳ 空
│   │   └── utils/                # logger · validators · errors
│   ├── data/db/                  # SQLite 数据库
│   └── vault/                    # Obsidian Vault (00-Projects ~ 04-Learning)
├── frontend/                     # React 前端
│   └── src/
│       ├── App.tsx               # 路由 + QueryClientProvider
│       ├── main.tsx              # 入口
│       ├── types/index.ts        # 共享类型（⚠️ 未被使用）
│       ├── services/api.ts       # fetch 封装
│       ├── components/layout/    # MainLayout · Sidebar
│       └── modules/              # 8 个页面
├── config/                       # YAML 配置三件套
│   ├── config.yaml
│   ├── models.yaml
│   └── agents.yaml
├── skills/                       # 3 个 Skill 定义（极简）
├── scripts/                      # setup / start (Win + Unix)
└── docs/wiki/                    # 本 Wiki
```

## 数据流（已实现链路）

### 智能对话（流式）

```
前端 ChatPage
  → WebSocket ws://localhost:8000/ws/chat
  → app/api/websocket.py: chat_endpoint
  → 落库 ChatMessage(user)
  → app/core/llm/client.py: chat_completion_stream
  → DeepSeek API (stream=True)
  → 逐 chunk 回传前端
  → 落库 ChatMessage(assistant)
```

> ⚠️ 已知缺陷：当前只传单条 user 消息给 LLM，未加载历史上下文（多轮失忆）。阶段 1 修复。

### 内容创作

```
前端 ContentPage
  → POST /api/v1/content/generate
  → app/modules/content/service.py: ContentService.generate_content
  → app/modules/content/generator.py: ContentGenerator.generate
  → app/modules/content/templates.py: get_prompt
  → app/core/llm/client.py: chat_completion
  → 落库 ContentHistory
  → 返回 content + variants + record_id
```

## 设计约定

- **API 前缀**：`/api/v1`
- **响应格式**：`{ "success": bool, "data": ..., "message"?: str }`
- **camelCase / snake_case**：API 出入参用 camelCase（如 `sessionId`），数据库字段用 snake_case（如 `session_id`），模型 `to_dict()` 负责转换
- **路径解析**：`settings.resolve_path()` 把相对路径解析到 `backend/` 目录下
- **LLM 抽象**：`chat_completion` / `chat_completion_stream` 是统一入口，当前实现指向 DeepSeek

---

*最后更新：2026-08-11*
