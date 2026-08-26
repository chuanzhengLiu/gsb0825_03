# BrewTimer ☕

手冲咖啡萃取计时器 —— 记录每一次冲煮，找到属于你的最佳方案。

## 技术栈

- **后端**：Python 3.12 + FastAPI + SQLAlchemy 2.0 + Pydantic v2
- **前端**：Vue 3 + Vite + Pinia + Vue Router
- **数据库**：MySQL 8
- **部署**：Docker + Docker Compose

## 功能亮点

- 🕐 分段计时器：闷蒸 → 注水 → 收尾，每段自动提示
- 🔊 Web Audio API 提示音
- 🔔 Web Notification 桌面通知
- 📖 冲煮方案库：V60 / 法压壶 / 爱乐压 / 虹吸壶等官方预设
- 📝 记录豆种、研磨、水温、时间、风味自评
- 📊 同支豆子历史记录对比，推荐最佳参数
- 🧪 基于粉重与液重估算萃取率
- 🌐 社区分享冲煮卡片

## 部署（Docker Compose）

```bash
# 1. 克隆项目后进入目录
cd BrewTimer

# 2. 配置环境变量（根目录 .env 供 compose 使用，必填，缺失会拒绝启动）
cp .env.example .env
# 编辑 .env：生产环境务必替换 MYSQL_ROOT_PASSWORD 和 SECRET_KEY
# SECRET_KEY 可用 openssl rand -hex 32 生成

# 3. 构建并后台启动（前端为 Nginx 托管的生产构建，非 dev server）
docker compose up -d --build

# 4. 访问
# 前端：http://localhost（端口由 .env 中 FRONTEND_PORT 控制，默认 80）
# 后端 API 文档：http://localhost/docs
```

## 本地开发（Docker，热更新）

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
# 前端（Vite dev server）：http://localhost:5173
# 后端：http://localhost:8000/docs，MySQL 暴露在本机 3306
```

> dev override 使用了 `!override` 语法，需要 Docker Compose v2.24+。

## 本地开发（不依赖 Docker）

### 1. 启动 MySQL

确保本地 MySQL 8 运行，并创建数据库：

```sql
CREATE DATABASE brewtimer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

复制并修改后端环境变量（位于 backend 目录下）：

```bash
cp backend/.env.example backend/.env
```

### 2. 启动后端

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173。

## 测试与 CI

```bash
cd backend
pytest   # 使用内存 SQLite，无需启动 MySQL
```

GitHub Actions（`.github/workflows/ci.yml`）会在 push / PR 时自动执行：
后端 pytest → 前端 `vite build` → `docker compose build` 镜像构建验证。

## API 文档

启动后端后访问：http://localhost:8000/docs

主要接口：

| 接口 | 说明 |
|------|------|
| `POST /api/auth/register` | 注册 |
| `POST /api/auth/login` | 登录 |
| `GET /api/users/me` | 当前用户 |
| `GET /api/recipes` | 方案列表 |
| `POST /api/recipes` | 新建方案 |
| `GET /api/brews` | 冲煮记录 |
| `POST /api/brews` | 新建记录 |
| `GET /api/brews/insights/compare` | 历史对比分析 |
| `GET /api/social/posts` | 社区动态 |

## 项目结构

```
BrewTimer/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── models.py        # SQLAlchemy 数据模型
│   │   ├── schemas.py       # Pydantic 校验模型
│   │   ├── auth.py          # JWT 认证
│   │   ├── database.py      # 数据库连接
│   │   ├── config.py        # 配置
│   │   └── routers/         # 业务路由
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── views/           # 页面
│   │   ├── stores/          # Pinia 状态
│   │   ├── api/             # API 封装
│   │   ├── router/          # Vue Router
│   │   └── assets/style.css # 主题样式
│   ├── nginx.conf           # 生产 Nginx 配置（SPA 回退 + /api 反代）
│   ├── package.json
│   └── Dockerfile           # 多阶段：dev(Vite) / build / prod(Nginx)
├── .github/workflows/ci.yml # CI：后端测试 + 前端构建 + 镜像构建
├── .env.example             # Compose 环境变量模板（复制为根目录 .env）
├── docker-compose.yml       # 生产部署（默认）
├── docker-compose.dev.yml   # 本地开发 override（热更新）
└── README.md
```

## 贡献

欢迎提交 Issue 和 PR。

## License

MIT
