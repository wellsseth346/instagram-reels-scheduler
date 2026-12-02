"""
migrate_to_multiusuario.py — Migração do banco de dados para multiusuário.

Faz:
1. Cria a tabela `users`.
2. Adiciona coluna `user_id` (FK para users) na tabela `posts`.
3. Adiciona colunas de credenciais criptografadas na tabela `users`.
5. Associa todos os posts sem dono ao primeiro usuário cadastrado (por created_at).

USO:
    python migrate_to_multiusuario.py

PRÉ-REQUISITOS:
    - Instalar dependências: pip install bcrypt cryptography
    - Definir ENCRYPTION_KEY no .env
"""

import os
import sys
from datetime import datetime

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, ForeignKey, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.sql import func
from sqlalchemy import inspect

# Garante que o diretório do projeto está no path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

from database import engine as original_engine, SessionLocal as original_sessionlocal
from models import Base, Post

ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")
if not ENCRYPTION_KEY:
    print("❌ ERRO: ENCRYPTION_KEY não definida no .env")
    print("   Gere com: python -c \"import secrets, base64; print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())\"")
    sys.exit(1)


def column_exists(inspector, table_name, column_name):
    """Verifica se uma coluna já existe em uma tabela."""
    cols = [c["name"] for c in inspector.get_columns(table_name)]
    return column_name in cols


def table_exists(inspector, table_name):
    """Verifica se uma tabela já existe."""
    return table_name in inspector.get_table_names()


def run_migration():
    print("🔄 Iniciando migração para multiusuário...")
    inspector = inspect(original_engine)

    # 1. Criar tabela users (se não existir)
    if not table_exists(inspector, "users"):
        print("📋 Criando tabela 'users'...")
        Base.metadata.tables["users"].create(bind=original_engine)
        print("   ✅ Tabela 'users' criada.")
    else:
        print("   ⏭️  Tabela 'users' já existe, pulando criação.")

    # 2. Adicionar coluna user_id em posts (se não existir)
    if not column_exists(inspector, "posts", "user_id"):
        print("📋 Adicionando coluna 'user_id' em 'posts'...")
        with original_engine.connect() as conn:
            conn.execute(text(
                "ALTER TABLE posts ADD COLUMN user_id INTEGER REFERENCES users(id)"
            ))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_posts_user_id ON posts(user_id)"))
            conn.commit()
        print("   ✅ Coluna 'user_id' adicionada.")
    else:
        print("   ⏭️  Coluna 'user_id' já existe, pulando.")

    # 3. Adicionar colunas de credenciais criptografadas em users (se não existirem)
    credenciais = [
        ("instagram_access_token_encrypted", "TEXT"),
        ("instagram_account_id_encrypted", "TEXT"),
        ("app_id_encrypted", "TEXT"),
        ("app_secret_encrypted", "TEXT"),
    ]
    for col_name, col_type in credenciais:
        if not column_exists(inspector, "users", col_name):
            print(f"📋 Adicionando coluna '{col_name}' em 'users'...")
            with original_engine.connect() as conn:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}"))
                conn.commit()
            print(f"   ✅ Coluna '{col_name}' adicionada.")
        else:
            print(f"   ⏭️  Coluna '{col_name}' já existe, pulando.")

    # 4. Associar posts sem dono ao primeiro usuário cadastrado
    db = original_sessionlocal()
    try:
        posts_sem_dono = db.query(Post).filter(Post.user_id == None).all()  # noqa: E711
        if not posts_sem_dono:
            print("   ⏭️  Nenhum post sem dono, nada a associar.")
        else:
            primeiro_usuario = db.query(__import__("models", fromlist=["User"]).User).order_by(__import__("models", fromlist=["User"]).User.created_at.asc()).first()
            if not primeiro_usuario:
                print("   ⚠️  AVISO: Existem posts sem dono, mas não há usuários cadastrados.")
                print("      Cadastre um usuário e rode esta migração novamente para associá-los.")
            else:
                for post in posts_sem_dono:
                    post.user_id = primeiro_usuario.id
                db.commit()
                print(f"   ✅ {len(posts_sem_dono)} post(s) associado(s) ao usuário '{primeiro_usuario.email}'.")
    finally:
        db.close()

    print()
    print("✅ Migração concluída com sucesso!")


if __name__ == "__main__":
    run_migration()
