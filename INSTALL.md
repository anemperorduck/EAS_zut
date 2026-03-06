# 校园百事通系统安装指南

## 系统要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn
- MySQL 5.7+ 或 MySQL 8.0+

## 安装步骤

### 1. 克隆项目
```bash
git clone <项目地址>
cd baishitong
```

### 2. 安装后端依赖
```bash
cd backend
pip install -r requirements.txt
```

### 3. 安装前端依赖
```bash
cd ../frontend
npm install
```

### 4. 配置MySQL数据库
系统已配置为使用MySQL数据库，连接信息如下：
- 主机：10.36.33.203
- 端口：3306
- 用户：acng
- 密码：729467
- 数据库：campus_system

如需修改数据库配置，请编辑 `backend/app.py` 文件中的数据库连接信息。

## 启动系统

### 方法一：使用启动脚本（推荐）
在项目根目录运行：
```bash
start.bat
```

启动脚本会自动：
1. 初始化MySQL数据库
2. 启动后端服务
3. 启动前端服务

### 方法二：手动启动

#### 初始化数据库
```bash
cd backend
python init_database.py
```

#### 启动后端
```bash
cd backend
python app.py
```
后端将在 http://localhost:5000 启动

#### 启动前端
```bash
cd frontend
npm run dev
```
前端将在 http://localhost:3000 启动

## 功能说明

### 用户注册
- 学生：昵称 + 学号 + 密码
- 管理员：昵称 + 工号 + 密码

### 主要功能模块

#### 1. 智能问答
- 支持多种咨询类别：
  - 各学院各部门办公室上班信息
  - 选课的课程评价
  - 入团入党信息咨询
  - 其他问题
- 实时对话界面
- 聊天历史记录

#### 2. 新闻公告
- 查看校园新闻和公告
- 支持分类筛选
- 用户可发布公告（需要登录）
- 分页显示

#### 3. 个人信息
- 查看个人资料
- 编辑个人信息
- 查看聊天历史
- 分页显示历史记录

#### 4. 数字人
- 虚拟校园助手
- 语音和文字交互
- 功能菜单快速访问
- 实时对话记录

## API 接口说明

### 认证相关
- `POST /api/register` - 用户注册
- `POST /api/login` - 用户登录
- `GET /api/user/profile` - 获取用户信息

### 聊天相关
- `POST /api/chat` - 与大模型对话
- `GET /api/chat/history` - 获取聊天历史
- `GET /api/categories` - 获取咨询类别

### 新闻相关
- `GET /api/news` - 获取新闻列表
- `POST /api/news` - 发布新闻公告

## 数据库

系统使用MySQL数据库，数据库名为 `campus_system`。

### 数据表结构
- `users` - 用户表
- `news` - 新闻公告表
- `chat_history` - 聊天历史表

### 数据库配置
如需修改数据库连接信息，请编辑 `backend/app.py` 文件中的以下变量：
```python
MYSQL_HOST = "10.36.33.203"
MYSQL_PORT = 3306
MYSQL_USER = "acng"
MYSQL_PASSWORD = "729467"
MYSQL_DATABASE = "campus_system"
```

## 大模型集成

目前系统使用模拟回答，您需要：

1. 在 `backend/app.py` 中找到 `chat_with_ai` 函数
2. 替换 TODO 注释部分的大模型调用代码
3. 集成您选择的大模型 API

## 自定义配置

### 后端配置
在 `backend/app.py` 中可以修改：
- 数据库连接信息
- JWT 密钥
- 服务器端口

### 前端配置
在 `frontend/vite.config.js` 中可以修改：
- 开发服务器端口
- API 代理配置

## 部署说明

### 生产环境部署

#### 后端部署
1. 使用 gunicorn 或 uwsgi 部署 Flask 应用
2. 配置 Nginx 反向代理
3. 设置环境变量
4. 确保MySQL数据库可访问

#### 前端部署
1. 构建生产版本：`npm run build`
2. 将 `dist` 目录部署到 Web 服务器
3. 配置 API 代理

## 故障排除

### 常见问题

1. **MySQL连接失败**
   - 检查MySQL服务是否运行
   - 验证连接信息是否正确
   - 确保用户有创建数据库的权限

2. **端口被占用**
   - 修改 `backend/app.py` 中的端口号
   - 修改 `frontend/vite.config.js` 中的端口号

3. **数据库表创建失败**
   - 检查MySQL用户权限
   - 确保数据库存在
   - 运行 `python init_database.py` 重新初始化

4. **前端无法连接后端**
   - 检查后端是否正常启动
   - 检查 `vite.config.js` 中的代理配置
   - 确认MySQL连接正常

5. **依赖安装失败**
   - 更新 pip：`pip install --upgrade pip`
   - 更新 npm：`npm install -g npm@latest`
   - 检查Python和Node.js版本

## 技术支持

如有问题，请检查：
1. 控制台错误信息
2. 网络连接状态
3. MySQL服务状态
4. 依赖版本兼容性

## 更新日志

### v1.1.0
- 迁移到MySQL数据库
- 优化数据库连接配置
- 添加数据库初始化脚本
- 改进错误处理机制

### v1.0.0
- 初始版本发布
- 基础用户认证系统
- 智能问答功能
- 新闻公告系统
- 个人信息管理
- 数字人交互界面 