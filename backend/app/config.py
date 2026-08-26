from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    app_name: str = "BrewTimer"
    debug: bool = False

    # 本地裸跑（非 Docker）默认连本机 MySQL；Docker 部署由 compose 注入 DATABASE_URL；
    # 测试由 conftest.py 注入 SQLite
    database_url: str = "mysql+pymysql://root:brewtimer@localhost:3306/brewtimer"
    # 必填、无默认值：避免把内置密钥带进生产。
    # 本地开发从 backend/.env 读取，Docker/CI 由环境变量注入
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days


@lru_cache()
def get_settings() -> Settings:
    return Settings()
