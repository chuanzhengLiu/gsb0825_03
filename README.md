# BrewTimer ☕

手冲咖啡萃取计时器 —— 记录每一次冲煮，找到属于你的最佳方案。

## 技术栈

- **后端**：Python 3.12 + FastAPI + SQLAlchemy 2.0 + Pydantic v2
- **前端**：Vue 3 + Vite + Pinia + Vue Router
- **数据库**：MySQL 8
- **部署**：Docker + Docker Compose（前端由 Nginx 托管并反代 API）
- **CI**：GitHub Actions（pytest + 前端构建检查）

## 功能亮点

- 🕐 分段计时器：闷蒸 → 注水 → 收尾，每段自动提示
- 🔊 Web Audio API 提示音
- 🔔 Web Notification 桌面通知
- 📖 冲煮方案库：V60 / 法压壶 / 爱乐压 / 虹吸壶等官方预设
- 📝 记录豆种、研磨、水温、时间、风味自评
- 📊 同支豆子历史记录对比，推荐最佳参数
- 🧪 基于粉重与液重估算萃取率
- 🌐 社区分享冲煮卡片

## 生产部署（Docker Compose）

```bash
# 1. 克隆项目后进入目录
cd BrewTimer

# 2. 创建环境变量文件并修改密钥
cp .env.example .env
# 编辑 .env，至少修改：
#   MYSQL_ROOT_PASSWORD — 数据库 root 密码
#   SECRET_KEY          — JWT 签名密钥，生成方式：openssl rand -hex 32

# 3. 启动（生产模式）
docker compose -f docker-compose.yml up -d --build

# 4. 访问
# 前端：http://localhost          （默认 80 端口，可通过 FRONTEND_PORT 修改）
# 后端 API 文档：http://localhost:8000/docs
```

> **注意**：生产部署时确保仓库中没有 `docker-compose.override.yml`（该文件用于本地开发，会自动被 `docker compose up` 加载）。如果它存在，使用 `-f docker-compose.yml` 显式指定只加载生产配置。

## 本地开发（Docker，推荐）

`docker-compose.override.yml` 会被 Compose 自动加载，提供：
- 后端代码热重载（uvicorn --reload）
- 前端 Vite dev server + HMR
- 前端运行在 **5173** 端口

```bash
# 先准备 .env（开发用默认值即可，也可自行修改）
cp .env.example .env

# 启动（自动合并 docker-compose.yml + docker-compose.override.yml）
docker compose up --build

# 前端：http://localhost:5173
# 后端：http://localhost:8000/docs
```

## 本地开发（不依赖 Docker）

### 1. 启动 MySQL

确保本地 MySQL 8 运行，并创建数据库：

```sql
CREATE DATABASE brewtimer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

复制并修改 `backend/.env`：

```bash
cp backend/.env.example backend/.env
# 编辑 backend/.env，填入本地数据库密码和 SECRET_KEY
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

## 运行测试

后端测试使用内存 SQLite，无需外部数据库：

```bash
cd backend
pip install -r requirements.txt
pytest
```

测试在每次 push 和 Pull Request 时由 GitHub Actions 自动运行（见 `.github/workflows/ci.yml`）。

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
├── .github/workflows/ci.yml # GitHub Actions CI
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── models.py        # SQLAlchemy 数据模型
│   │   ├── schemas.py       # Pydantic 校验模型
│   │   ├── auth.py          # JWT 认证
│   │   ├── database.py      # 数据库连接
│   │   ├── config.py        # 配置（环境变量）
│   │   └── routers/         # 业务路由
│   ├── tests/               # pytest 测试
│   ├── .env.example         # 本地开发环境变量模板
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── views/           # 页面
│   │   ├── stores/          # Pinia 状态
│   │   ├── api/             # API 封装
│   │   ├── router/          # Vue Router
│   │   └── assets/style.css # 主题样式
│   ├── nginx.conf           # 生产环境 Nginx 配置
│   ├── package.json
│   └── Dockerfile           # 多阶段构建（dev / build / production）
├── .env.example             # Docker Compose 环境变量模板
├── docker-compose.yml       # 生产环境编排
├── docker-compose.override.yml  # 本地开发覆盖（自动加载）
└── README.md
```

## 环境变量说明

根目录 `.env`（用于 Docker Compose）：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `MYSQL_ROOT_PASSWORD` | MySQL root 密码（必填） | — |
| `MYSQL_DATABASE` | 数据库名 | `brewtimer` |
| `SECRET_KEY` | JWT 签名密钥（必填，用 `openssl rand -hex 32` 生成） | — |
| `DEBUG` | 调试模式 | `false` |
| `CORS_ORIGINS` | 允许的前端来源，逗号分隔；nginx 反代时留空 | 空 |
| `FRONTEND_PORT` | 前端宿主机端口 | `80` |
| `BACKEND_PORT` | 后端宿主机端口 | `8000` |

## 贡献

欢迎提交 Issue 和 PR。

## License

MIT
