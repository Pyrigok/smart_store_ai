from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

from app.database import Base
from app.settings import settings
# Import models so they are registered in Base.metadata.
from app.models import CartItem, Customer


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Database connection is loaded from application settings.
# Escape percent signs for ConfigParser interpolation.
config.set_main_option(
    "sqlalchemy.url",
    settings.sqlalchemy_postgres_url.replace("%", "%%"),
)


# Will be connected to SQLAlchemy Base metadata later.
target_metadata = Base.metadata

CHECKPOINTER_TABLES = {
    "checkpoints",
    "checkpoint_blobs",
    "checkpoint_migrations",
    "checkpoint_writes",
}


def include_name(name, type_, parent_names):
    """
    Excludes LangGraph checkpointer tables from Alembic autogeneration.
    """
    if type_ == "table" and name in CHECKPOINTER_TABLES:
        return False

    return True


def run_migrations_offline() -> None:
    """
    Run migrations without creating a database connection.
    """
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        include_name=include_name,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations using a synchronous PostgreSQL connection.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_name=include_name,
        )

        with context.begin_transaction():
            context.run_migrations()

    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
