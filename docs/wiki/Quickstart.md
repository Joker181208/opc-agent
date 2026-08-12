# 快速开始

## 环境要求

| 软件 | 最低版本 | 验证命令 |
|------|----------|----------|
| Python | 3.11+ | `python --version` |
| Node.js | 20+ | `node --version` |
| Git | 任意 | `git --version` |

另需一个 **DeepSeek API Key**（当前唯一启用的 LLM）：https://platform.deepseek.com/api_keys

## 安装

### Windows

```bash
scripts\setup.bat
```

### Mac / Linux

```bash
bash scripts/setup.sh
```

脚本会：
1. 创建 `backend/venv` 虚拟环境
2. 安装 Python 依赖（`requirements.txt`）
3. 安装前端依赖（`npm install`）

> ⚠️ `setup.sh` 缺 `set -e`，若某步失败不会中止，请留意输出。
> ⚠️ 脚本需从仓库根目录运行，否则相对路径 `cd` 会失败。

## 配置 API Key

1. 进入 `backend/` 目录
2. 复制 `.env.example` 为 `.env`（仓库已带 `.env`，可直接编辑）
3. 填入 DeepSeek Key：

```env
DEEPSEEK_API_KEY=sk-你的deepseek密钥
# 以下可选，当前未启用
ANTHROPIC_API_KEY=
OPENAI_API_KEY=
```

`.env` 完整字段见 [配置参考](./Configuration)。

## 启动服务

### Windows

```bash
scripts\start.bat
```

会打开两个 cmd 窗口分别跑后端和前端。

### Mac / Linux

```bash
bash scripts/start.sh
```

后台运行后端 + 前端，Ctrl+C 同时停止。

> 启动前需确保 `setup` 已执行且 venv 存在，`start` 脚本不校验。

## 访问

| 地址 | 说明 |
|------|------|
| http://localhost:5173 | 前端界面 |
| http://localhost:8000 | 后端 API |
| http://localhost:8000/docs | Swagger API 文档 |
| http://localhost:8000/health | 健康检查 |

## 首次使用

### 1. 内容创作（可用）

1. 进入「内容创作」页面
2. 选择平台（小红书 / 抖音）
3. 选择内容类型（选题 / 标题 / 文案 / 脚本）
4. 输入主题，点击「生成内容」

> ⚠️ 目前模板覆盖 6 种组合，`小红书+脚本` 和 `抖音+文案` 缺失会报错（阶段 1 修复）。

### 2. 智能对话（可用，流式）

1. 进入「智能对话」页面
2. 直接输入消息发送

> ⚠️ 当前为单轮响应，不记忆上文（阶段 1 修复）。

### 3. 知识库设置（可选）

将 Obsidian 笔记放入 `backend/vault/` 对应子目录，或编辑 `.env` 的 `OBSIDIAN_VAULT_PATH` 指向你的 Vault。

建议目录结构：

```
vault/
├── 00-Projects/     # 项目方案
├── 01-Templates/    # 文案模板
├── 02-SOPs/         # 工作流程
├── 03-Data/         # 历史数据
├── 04-Learning/     # 学习资料
└── 05-Assets/       # 素材资源
```

> 知识库检索功能（向量搜索）尚未实现，阶段 2 落地。

## 常见问题

**端口被占用？** 检查 5173 / 8000，或修改 `backend/.env` 的 `API_PORT` 和 `frontend/vite.config.ts` 的 `server.port`。

**启动报 ModuleNotFoundError？** 确认 venv 已激活、依赖已装：`backend/venv/Scripts/python.exe -m pip install -r backend/requirements.txt`。

**对话返回"DeepSeek API Key 未配置"？** 检查 `backend/.env` 的 `DEEPSEEK_API_KEY` 是否已填真实值（非 `your_...` 占位符）。

**前端页面白屏？** 看浏览器控制台；多数是后端未启动导致 `/api` 代理失败。

---

*最后更新：2026-08-11*
