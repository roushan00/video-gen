"""python -m scripts.create_tables"""
from app.db.session import engine
from app.models import project  # noqa: F401
from app.models.base import Base

Base.metadata.create_all(engine)
print("Tables created")
