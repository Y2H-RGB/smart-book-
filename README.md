# 智能图书问答助手 (Smart Book Assistant)

这是一个基于 FastAPI + 原生 JS 实现的 RAG 智能问答系统。

## 技术栈
- 前端：HTML5, CSS3, 原生 JavaScript (Fetch API 流式处理)
- 后端：Python, FastAPI
- 数据库：SQLite
- AI 框架：LangChain / RAG

## 如何运行
1. 安装依赖：`pip install -r requirements.txt`
2. 配置环境变量：复制 `.env.example` 为 `.env` 并填入你的 API Key
3. 启动后端：`uvicorn main:app --reload`
4. 浏览器访问：`http://localhost:8000/static/index.html`## 界面展示
### 登录页
![登录页](./images/login.png)
### 问答界面
![问答界面](./images/chat.png)
