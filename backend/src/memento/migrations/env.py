from alembic import context
from sqlalchemy import create_engine

from memento import models  # noqa: F401  (registers the tables)
from memento.db import Base

engine = create_engine(context.config.get_main_option("sqlalchemy.url"))
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
