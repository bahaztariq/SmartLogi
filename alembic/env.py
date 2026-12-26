from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context
from smartlogi.core.config import get_settings
from smartlogi.infrastructure.database import Base

# Import models so Alembic can detect metadata
from smartlogi.modules.auth import models as auth_models  # noqa: F401
from smartlogi.modules.chatbot import models as chatbot_models  # noqa: F401
from smartlogi.modules.clients_expediteurs import models as clients_models  # noqa: F401
from smartlogi.modules.colis import models as colis_models  # noqa: F401
from smartlogi.modules.destinataires import models as destinataires_models  # noqa: F401
from smartlogi.modules.historique_livraison import models as historique_models  # noqa: F401
from smartlogi.modules.livreurs import models as livreurs_models  # noqa: F401
from smartlogi.modules.zones import models as zones_models  # noqa: F401

config = context.config
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
