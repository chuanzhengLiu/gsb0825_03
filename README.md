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

## Docker 部署（生产形态）

```bash
# 1. 克隆项目后进入目录
cd BrewTimer

# 2. 准备环境变量（compose 自动读取根目录 .env）
cp .env.example .env
# 编辑 .env：务必修改 MYSQL_ROOT_PASSWORD 和 SECRET_KEY
# SECRET_KEY 可用 openssl rand -hex 32 生成

# 3. 启动（显式指定生产 compose，避免加载开发用 override）
docker compose -f docker-compose.yml up -d --build

# 4. 访问
# 前端（nginx 托管静态产物，/api 反代后端）：http://localhost:8080
# 后端 API 文档：http://localhost:8000/docs
```

生产形态说明：前端镜像为多阶段构建（Vite 构建 → nginx 托管），不包含 dev server；
后端以非 root 用户运行 uvicorn；MySQL 端口仅绑定到 127.0.0.1，不对宿主机外网暴露。

## 本地开发

### 方式一：Docker（带热重载）

直接 `docker compose up` 会自动合并 [docker-compose.override.yml](docker-compose.override.yml)：
后端 `uvicorn --reload` 并挂载源码，前端走 Vite dev server。

```bash
cp .env.example .env   # 开发环境可直接使用示例值
docker compose up
```

- 前端：http://localhost:5173（Vite，/api 自动代理到后端容器）
- 后端：http://localhost:8000

### 方式二：不依赖 Docker

1. 启动本地 MySQL 8 并创建数据库：

```sql
CREATE DATABASE brewtimer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. 配置 `backend/.env`（可从 `backend/.env.example` 复制）：

```env
DATABASE_URL=mysql+pymysql://root:your_password@localhost:3306/brewtimer
SECRET_KEY=dev-only-secret-key-change-me-0123456789
DEBUG=true
```

3. 启动后端：

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

4. 启动前端：

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173。

## 测试

```bash
cd backend
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

测试使用内存 SQLite，无需 MySQL。CI（[.github/workflows/ci.yml](.github/workflows/ci.yml)）会在
推送和 PR 时自动运行：后端 pytest、前端 `npm run build`、生产 Docker 镜像构建校验。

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
├── .github/workflows/ci.yml # CI：pytest + 前端构建 + 镜像构建
├── .env.example             # 部署用环境变量模板（复制为 .env）
├── docker-compose.yml       # 生产形态：nginx 前端 + uvicorn 后端 + MySQL
├── docker-compose.override.yml  # 本地开发覆盖：热重载 + Vite dev server
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── models.py        # SQLAlchemy 数据模型
│   │   ├── schemas.py       # Pydantic 校验模型
│   │   ├── auth.py          # JWT 认证
│   │   ├── database.py      # 数据库连接
│   │   ├── config.py        # 配置（密钥必填，启动时校验）
│   │   └── routers/         # 业务路由
│   ├── tests/               # pytest（内存 SQLite）
│   ├── requirements.txt     # 生产依赖
│   ├── requirements-dev.txt # 测试依赖（pytest/httpx）
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── views/           # 页面
│   │   ├── stores/          # Pinia 状态
│   │   ├── api/             # API 封装
│   │   ├── router/          # Vue Router
│   │   └── assets/style.css # 主题样式
│   ├── nginx.conf           # 生产镜像 nginx 配置（SPA + /api 反代）
│   ├── package.json
│   └── Dockerfile           # 多阶段：dev / build / prod
└── README.md
```

## 贡献

欢迎提交 Issue 和 PR。

## License

MIT
