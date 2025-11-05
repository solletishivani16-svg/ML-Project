from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. Database URL
# For SQLite, the database file is located at the path.
# connect_args is needed for SQLite to allow multiple threads to access the same connection,
# which is necessary for FastAPI's dependency injection.

SQLALCHEMY_DATABASE_URL = "sqlite:///./storage.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 2. SessionLocal
# Each instance of SessionLocal is a database session.
# The sessionmaker class is configured to not immediately commit changes (autocommit=False)
# and not immediately flush pending changes (autoflush=False).

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Declarative Base
# Base class for your database models to inherit from.
#print("Creating Declarative Base")
Base = declarative_base()

# 4. Dependency to get DB Session
# This function creates a session and yields it, making sure it is closed in the 'finally' block.
# This pattern is used with FastAPI's Depends().

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# print("Database setup complete.")