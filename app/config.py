import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://river_user:dev_password@localhost:5433/river_db",
)

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://riverrun:dev_password@localhost:5672/%2F")

TREND_TOLERANCE_CM = float(os.getenv("TREND_TOLERANCE_CM", "2"))

ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "dev-admin-key")