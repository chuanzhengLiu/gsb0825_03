"""Pytest 配置与共享 fixtures。

关键点：
- 在导入应用之前把 DATABASE_URL / SECRET_KEY 指向测试用的 SQLite，避免连到真实 MySQL；
- 每个测试用例使用独立的内存 SQLite（StaticPool 保证同一连接），测试间完全隔离；
- 通过 dependency_overrides 覆盖 get_db，所有接口的 DB 访问都走测试库。
"""
import os

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "test-secret-key-ci-only-not-for-prod")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app import models  # noqa: F401  确保所有模型都被注册到 Base.metadata


@pytest.fixture
def client():
    """每个测试一个全新的内存数据库 + TestClient。"""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# ------------------ 辅助函数 ------------------
def register(client, username="alice", email=None, password="secret123", **extra):
    email = email or f"{username}@example.com"
    payload = {"username": username, "email": email, "password": password, **extra}
    return client.post("/api/auth/register", json=payload)


def login(client, username="alice", password="secret123"):
    return client.post("/api/auth/login", json={"username": username, "password": password})


def auth_headers(client, username="alice", email=None, password="secret123"):
    register(client, username, email, password)
    token = login(client, username, password).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ------------------ 请求体构造器 ------------------
def make_recipe(**overrides):
    payload = {
        "name": "测试方案",
        "method": "v60",
        "is_public": False,
        "water_temp_c": 92.0,
        "coffee_weight_g": 15.0,
        "water_weight_g": 240.0,
        "grind_size": "中细研磨",
        "total_time_seconds": 150,
        "steps": [
            {"name": "闷蒸", "duration_seconds": 30, "target_water_g": 30, "note": "排气"},
            {"name": "注水", "duration_seconds": 120, "target_water_g": 240, "note": "绕圈"},
        ],
        "description": "desc",
    }
    payload.update(overrides)
    return payload


def make_brew(**overrides):
    payload = {
        "recipe_id": None,
        "bean_name": "耶加雪菲",
        "bean_origin": "埃塞俄比亚",
        "roast_level": "浅烘",
        "grind_size": "中细研磨",
        "water_temp_c": 92.0,
        "coffee_weight_g": 15.0,
        "water_weight_g": 240.0,
        "beverage_weight_g": 225.0,
        "total_time_seconds": 150,
        "acidity_score": 4,
        "sweetness_score": 3,
        "bitterness_score": 2,
        "body_score": 3,
        "overall_score": 4,
        "notes": "不错",
        "is_public": False,
    }
    payload.update(overrides)
    return payload


# ------------------ 常用 fixtures ------------------
@pytest.fixture
def auth(client):
    """默认已登录用户 alice 的鉴权头。"""
    return auth_headers(client)


@pytest.fixture
def user_factory(client):
    """返回一个可创建多个用户并拿到鉴权头的工厂函数。"""
    def make(username, password="secret123"):
        return auth_headers(client, username=username, password=password)
    return make
