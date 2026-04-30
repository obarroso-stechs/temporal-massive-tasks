from configurations.env import env

DATABASE_URL: str = env.str(
    "DATABASE_URL",
    "postgresql+asyncpg://postgres:1234@localhost:5432/temporal_tasks",
)
