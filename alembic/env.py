"""Запуск миграций с настройками подключения приложения."""

from logging.config import fileConfig

from alembic import context

from database import Base, database_url, engine
import models  # Регистрирует таблицы в Base.metadata.

if context.config.config_file_name:
    fileConfig(context.config.config_file_name)

if context.is_offline_mode():
    context.configure(url=database_url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
