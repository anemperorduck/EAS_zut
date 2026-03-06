# 校园百事通网站

一个基于Flask后端和Vue3前端的校园信息服务平台，提供大模型交互、新闻公告、个人信息管理等功能。

## 功能特性

- 用户注册登录（学生/管理员）
- 大模型智能问答
- 校园新闻公告
- 个人信息管理
- 数字人交互
- 多领域咨询（办公信息、课程评价、党团信息等）

## 技术栈

- 后端：Python Flask
- 前端：Vue3 + Element Plus
- 数据库：SQLite
- 大模型：待集成

## 项目结构

```
baishitong/
├── backend/          # Flask后端
├── frontend/         # Vue3前端
├── database/         # 数据库文件
└── README.md         # 项目说明
```

## 快速开始

1. 安装后端依赖
```bash
cd backend
pip install -r requirements.txt
```

2. 安装前端依赖
```bash
cd frontend
npm install
```

3. 启动后端服务
```bash
cd backend
python app.py
```

4. 启动前端服务
```bash
cd frontend
npm run dev
```

## 用户角色

- **学生**：昵称 + 学号 + 密码
- **管理员**：昵称 + 工号 + 密码 