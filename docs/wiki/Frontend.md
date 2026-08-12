# 前端文档

## 技术栈

React 18 + TypeScript + Vite 5 + Tailwind CSS 3。

## 入口与路由

`src/main.tsx` 挂载 `<App />`（StrictMode）。

`src/App.tsx`：
- `QueryClientProvider` 包裹（⚠️ 仅挂载，页面实际用原生 fetch）
- `BrowserRouter` 路由表，全部嵌套在 `<MainLayout />` 下

| 路径 | 组件 | 状态 |
|------|------|------|
| `/` | `DashboardPage` | ⚠️ 快捷入口真实，数据面板桩 |
| `/chat` | `ChatPage` | ✅ 可用 |
| `/content` | `ContentPage` | ✅ 可用 |
| `/ads` | `AdsPage` | ❌ 桩（alert） |
| `/reports` | `ReportsPage` | ❌ 桩（setTimeout） |
| `/knowledge` | `KnowledgePage` | ❌ 桩（硬编码数据） |
| `/skills` | `SkillsPage` | ❌ 桩（硬编码数据） |
| `/settings` | `SettingsPage` | ⚠️ 读取真实，保存是桩 |

## 布局

`components/layout/MainLayout.tsx`：flex 布局，左侧 Sidebar + 右侧 `<Outlet />`。

`components/layout/Sidebar.tsx`：深色侧栏，8 个 `NavLink`（`/` 加 `end`），激活态样式，底部版本号。

## 服务层

`services/api.ts`（阶段0已修复）：

- `fetchApi<T>(path, options)` 统一封装：FormData 时不设 Content-Type（让浏览器加 boundary），JSON 时设 `application/json`；空响应（204）安全处理。
- `api` 对象：`get / post / put / delete / upload`

> ⚠️ `api` 对象实际未被页面使用。页面用相对路径 `/api/v1/...`（靠 Vite proxy），而 `api.ts` 用绝对 `http://localhost:8000`。阶段 4 统一。

## 类型

`src/types/index.ts` 定义了 `ChatMessage`、`ChatSession`、`ContentHistory`、`AdsData`、`ReportHistory`、`AgentConfig`、`ApiResponse`。

> ⚠️ 这些共享类型**未被任何页面使用**，页面各自重定义本地 interface，且大小写不统一（共享是 camelCase，ContentPage 本地是 snake_case）。阶段 4 统一。

`src/vite-env.d.ts`（阶段0新增）：`/// <reference types="vite/client" />`，提供 `import.meta.env` 类型。

## 页面详解

### DashboardPage（仪表盘）⚠️
- 欢迎头 + 4 个快捷入口卡片（导航到其他模块，真实）
- "数据概览""最近活动"两块面板显示"功能开发中..."（桩）

### ChatPage（智能对话）✅
- 消息列表 + 加载态 + Enter 发送
- 调 `POST /api/v1/chat`，传 `{sessionId, agentRole: 'content-creator', message, useKnowledge}`
- `sessionId` 跨轮持久（localStorage 思路，实际用 state）
- ⚠️ `agentRole` 硬编码，无 Agent 选择器
- ⚠️ 无 Markdown 渲染（`marked` 装了没用）

### ContentPage（内容创作）✅
- 平台 × 内容类型 × 主题表单
- 调 `POST /api/v1/content/generate` + `GET /api/v1/content/history`
- 结果区 + 复制按钮 + 变体列表 + 历史列表点击切换
- ⚠️ 本地 `HistoryItem` 用 snake_case，与共享类型不一致

### AdsPage（投流分析）❌
- 平台选择 + 文件选择 + 统计卡片（显示 `--`）
- `handleUpload` 只 `alert('文件上传功能开发中...')`，无 API 调用
- 阶段 3 接通

### ReportsPage（复盘报告）❌
- 报告类型 + 日期范围 + 生成按钮 + 空历史面板
- `handleGenerate` 是 `setTimeout(1000)` + alert，无 API 调用
- 阶段0已删除未使用的 `Download` 导入（原会阻断 build）
- 阶段 3 接通

### KnowledgePage（知识库）❌
- 文件夹列表 + 搜索框 + 文件列表，全是**硬编码静态数据**
- 同步按钮无 handler
- 阶段 2 接通

### SkillsPage（Skills）❌
- 3 个 skill 卡片（硬编码数组）+ 空"调用日志"面板
- "配置"按钮无 handler
- 阶段 2 接通

### SettingsPage（设置）⚠️
- 三个 Tab：API Keys / 知识库 / 通用设置
- `GET /api/v1/config` 读取真实，用于显示"已配置"徽标
- ⚠️ 输入框不从已读配置回填
- ⚠️ `handleSave` 是 `setTimeout(500)` + alert，**不发请求**
- 阶段0已删除未使用的 `SettingsIcon` 导入
- 阶段 3 接通保存

## 构建配置

`vite.config.ts`：
- React 插件
- dev server `:5173`
- 代理：`/api` -> `http://localhost:8000`，`/ws` -> `ws://localhost:8000`

`tsconfig.json`：
- strict，`noUnusedLocals` + `noUnusedParameters` 开启（未使用导入会**阻断 build**）
- 路径别名 `@/*` -> `src/*`

`tailwind.config.js`：扫描 `index.html` + `src/**`，无 theme 扩展。

## 死依赖

以下声明于 `package.json` 但全项目未使用，阶段 4 清理：

- `zustand`
- `react-hook-form`
- `zod`
- `recharts`
- `marked`

---

*最后更新：2026-08-11*
