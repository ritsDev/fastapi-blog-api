from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import DATABASE_URL


# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL)

# Create Session Factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class
Base = declarative_base()


def ensure_blog_user_id_column():
    inspector = inspect(engine)
    if 'blogs' not in inspector.get_table_names():
        return

    columns = {column['name'] for column in inspector.get_columns('blogs')}
    if 'user_id' in columns:
        return

    with engine.begin() as connection:
        if engine.dialect.name == 'postgresql':
            connection.execute(text("ALTER TABLE blogs ADD COLUMN IF NOT EXISTS user_id INTEGER"))
        else:
            connection.execute(text("ALTER TABLE blogs ADD COLUMN user_id INTEGER"))


ensure_blog_user_id_column()
Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
