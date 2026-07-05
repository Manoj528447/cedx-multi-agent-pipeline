from .database import Base, engine

# IMPORTANT: import models so SQLAlchemy registers them
from . import models


def init_database():
    Base.metadata.create_all(bind=engine)