# 新媒体运营 OPC 智能体

## 项目概述

这是一个为新媒体运营打造的 AI 助手系统，提供以下功能：

- 内容创作：小红书文案、抖音脚本生成
- 投流分析：聚光、抖加数据分析和投放优化建议
- 复盘报告：自动生成周/月度复盘
- 知识库：Obsidian Vault 同步和向量检索
- Skills：可扩展的技能系统

## 技术栈

### 后端
- FastAPI - Web 框架
- SQLAlchemy - ORM
- Anthropic/OpenAI SDK - LLM 集成
- ChromaDB - 向量数据库

### 前端
- React 18 + TypeScript
- Vite
- Tailwind CSS
- React Router

## 目录结构

```
.
├── backend/
│   ├── app/
│   │   ├── api/          # API 路由
│   │   ├── core/         # 核心逻辑
│   │   ├── models/       # 数据模型
│   │   └── modules/     # 业务模块
│   └── main.py
├── frontend/
│   └── src/
│       ├── components/    # 组件
│       └── modules/     # 页面
├── skills/              # Skills 定义
└── scripts/            # 脚本
```

## 开发

### 启动开发
Windows:
```
scripts\setup.bat
scripts\start.bat
```

Mac/Linux:
```
bash scripts/setup.sh
bash scripts/start.sh
```
