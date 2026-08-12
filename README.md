# 新媒体运营 OPC 智能体

一个专为新媒体运营打造的 AI 助手系统，涵盖内容创作、投流分析、复盘报告、知识库管理等全流程功能。

## ✨ 功能特性

- **内容创作** - 小红书文案、抖音脚本自动生成
- **投流分析** - 聚光、抖加数据分析与优化建议
- **复盘报告** - 自动生成周/月度复盘，支持 Markdown 和 PPTX
- **知识库** - Obsidian Vault 双向同步，向量检索
- **Skill 系统** - 可扩展的技能模块
- **多模型支持** - Claude、OpenAI 等

## 🚀 快速开始

### 前置要求

- Python 3.11+
- Node.js 20+
- Git
- 一个 Anthropic API Key（用于 Claude）

### 1. 安装依赖

**Windows 用户：**
```bash
scripts\setup.bat
```

**Mac/Linux 用户：**
```bash
bash scripts/setup.sh
```

### 2. 配置环境变量

复制环境变量模板：
```bash
cd backend
copy .env.example .env  # Windows
# 或
cp .env.example .env    # Mac/Linux
```

编辑 `.env` 文件，填入你的 API Key：
```env
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...  # 可选
```

### 3. 启动服务

**Windows 用户：**
```bash
scripts\start.bat
```

**Mac/Linux 用户：**
```bash
bash scripts/start.sh
```

### 4. 访问应用

- 前端界面：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

## 📂 项目结构

```
.
├── backend/              # FastAPI 后端
│   ├── app/
│   │   ├── api/         # API 路由
│   │   ├── core/        # 核心逻辑
│   │   ├── models/      # 数据模型
│   │   └── modules/     # 业务模块
│   ├── data/            # 数据存储
│   └── vault/           # Obsidian Vault
├── frontend/            # React 前端
│   └── src/
│       ├── components/  # 组件
│       └── modules/     # 页面
├── config/              # 配置文件
├── skills/              # Skills 定义
├── scripts/             # 脚本
└── README.md
```

## 📝 开发指南

详细的开发指南请查看 [README.md](./README.md)
