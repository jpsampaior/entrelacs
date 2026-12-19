from alembic import context
from sqlalchemy import create_engine

from wellbeing.config import load_settings
from wellbeing.models import Base

# Tests pass their own database URL; otherwise the app settings decide.
url = context.config.get_main_option("sqlalchemy.url") or load_settings().database_url

engine = create_engine(url)
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
