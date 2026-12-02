"""
database.py — Conexão com o banco de dados SQLite.

Guarda os posts agendados: vídeo, legenda, data/hora, status, erro.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Arquivo do banco (fica na mesma pasta deste script)
SQLALCHEMY_DATABASE_URL = "sqlite:///./db.sqlite"

# Cria o engine do banco
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Sessão para conversar com o banco
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para os modelos (tabelas)
Base = declarative_base()


def get_db():
    """Retorna uma sessão do banco de dados."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()