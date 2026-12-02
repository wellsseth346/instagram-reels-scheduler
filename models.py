"""
models.py — Define as tabelas do banco de dados.

Tabelas:
- users: usuários do app (multiusuário)
- posts: posts agendados (pertencem a um user_id)

Tabela: posts
- id: número único
- user_id: dono do post (FK para users)
- video_url: link do vídeo na nuvem (R2 ou Supabase)
- video_local: caminho do vídeo temporário no computador
- legenda: texto do Reel
- scheduled_for: data e hora para publicar
- status: agendado | publicando | publicado | erro
- error_message: mensagem de erro, se houver
- created_at: quando foi criado

Tabela: users
- id: número único
- email: e-mail do usuário (único)
- password_hash: hash bcrypt da senha
- instagram_access_token_encrypted: token de acesso do Instagram (criptografado)
- instagram_account_id_encrypted: ID da conta business (criptografado)
- app_id_encrypted: App ID do Facebook (criptografado)
- app_secret_encrypted: App Secret do Facebook (criptografado)
- created_at: quando foi criado
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)

    # Credenciais do Instagram (criptografadas no banco)
    instagram_access_token_encrypted = Column(Text, nullable=True)
    instagram_account_id_encrypted = Column(Text, nullable=True)
    app_id_encrypted = Column(Text, nullable=True)
    app_secret_encrypted = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    posts = relationship("Post", back_populates="user")


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    video_url = Column(String, nullable=True)       # link na nuvem
    video_local = Column(String, nullable=True)      # caminho temporário
    legenda = Column(Text, nullable=False)
    scheduled_for = Column(DateTime, nullable=False) # quando publicar
    status = Column(String, default="agendado")      # agendado, publicando, publicado, erro
    error_message = Column(Text, nullable=True)      # erro, se houver
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="posts")
