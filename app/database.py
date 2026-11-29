import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# carga el entorno con el .env 
load_dotenv()

# alternando entre sqlite y supabase postgresql
#   CARAMEL_DB_MODE=local es la que fuerza sqlite caramel.db
#   CARAMEL_DB_MODE=online esa usa DATABASE_URL de .env postgresql
CARAMEL_DB_MODE = os.getenv("CARAMEL_DB_MODE", "").strip().lower()
if CARAMEL_DB_MODE == "local":
    DATABASE_URL = "sqlite:///./caramel.db"
else:
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./caramel.db")

# Ndriver psycopg2 instalado en el venv
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

IS_LOCAL_DB = DATABASE_URL.startswith("sqlite")

# motor según dialecto de la bdd sqlite o postgre
if IS_LOCAL_DB:
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    print("[Caramel DB] Modo activo: LOCAL (SQLite -> caramel.db)")
else:
    # producción para postgresql 
    # el pool_pre_ping evita desconexiones y verifica el ok antes de lanzar produccion
    # el pool_recycle recicla conexiones periódicamente
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=5,
        max_overflow=5,
        pool_timeout=30
    )
    print("[Caramel DB] Modo activo: ONLINE (PostgreSQL / Supabase Cloud)")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
