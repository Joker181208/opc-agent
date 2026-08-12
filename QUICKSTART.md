# 快速入门指南

## 🎯 5 分钟快速开始

### 第 1 步：安装软件

确保你的电脑上已经安装了：

- **Python 3.11+** - https://www.python.org/downloads/
- **Node.js 20+** - https://nodejs.org/
- **Git** - https://git-scm.com/downloads

验证安装：
```bash
python --version  # 或 python3 --version
node --version
git --version
```

### 第 2 步：安装项目依赖

**Windows 用户：**
双击运行：
```
scripts\setup.bat
```

**Mac/Linux 用户：**
```bash
bash scripts/setup.sh
```

这会自动安装 Python 和 Node.js 的依赖。

### 第 3 步：配置 API Key

1. 进入 `backend` 目录
2. 复制 `.env.example` 为 `.env`
3. 编辑 `.env`，填入你的 API Key：

```env
ANTHROPIC_API_KEY=sk-ant-你的密钥
OPENAI_API_KEY=sk-你的密钥  # 可选
```

### 第 4 步：启动服务

**Windows 用户：**
双击运行：
```
scripts\start.bat
```

**Mac/Linux 用户：**
```bash
bash scripts/start.sh
```

### 第 5 步：访问应用

打开浏览器访问：
- 前端界面：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs

---

## 📁 知识库设置

### Obsidian Vault 配置

1. 打开应用，进入「设置」→「知识库」
2. 设置你的 Obsidian Vault 路径
3. 或者直接将文件放入 `backend/vault/` 目录

建议的目录结构：
```
vault/
├── 00-Projects/     # 项目方案
├── 01-Templates/    # 文案模板
├── 02-SOPs/         # 工作流程
├── 03-Data/         # 历史数据
├── 04-Learning/     # 学习资料
└── 05-Assets/       # 素材资源
```

---

## 🚀 使用指南

### 1. 内容创作

1. 进入「内容创作」页面
2. 选择平台（小红书/抖音）
3. 选择内容类型（选题/标题/文案/脚本）
4. 输入主题或产品描述
5. 点击「生成内容」

### 2. 投流分析

1. 进入「投流分析」页面
2. 选择平台（聚光/抖加）
3. 上传 CSV 或 Excel 数据文件
4. 查看分析报告和优化建议

### 3. 复盘报告

1. 进入「复盘报告」页面
2. 选择报告类型（周报/月报/自定义）
3. 选择日期范围
4. 生成并下载报告

---

## 💡 常见问题

### 启动失败怎么办？

1. 检查端口 5173 和 8000 是否被占用
2. 检查 Python 和 Node.js 版本是否符合要求
3. 查看控制台错误信息

### API Key 怎么获取？

- Claude API: https://console.anthropic.com/
- OpenAI API: https://platform.openai.com/api-keys

### 数据安全吗？

- 所有数据都存储在你本地
- 不会上传到任何第三方服务器
- API Key 仅在本地使用

---

## 📞 获取帮助

查看以下文档：
- README.md - 项目概述
- PROJECT_STATUS.md - 项目进度和任务清单
- CLAUDE.md - 开发指南

---

*祝你使用愉快！✨*
