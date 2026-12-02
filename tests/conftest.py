"""conftest.py — Fixtures compartilhadas para testes automatizados do Agendador de Reels."""

import os
import sys
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Marca ambiente de teste para suporte a header X-Test-User-ID
os.environ["TESTING"] = "1"

# Garante que o diretório do projeto está no path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import app
from database import SessionLocal, engine
from models import Base, Post, User
from auth import hash_password, create_session_token


class AuthenticatedTestClient(TestClient):
    """TestClient que adiciona header X-Test-User-ID a todas as requisições."""

    def __init__(self, *args, user_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._test_user_id = user_id

    def request(self, method, url, **kwargs):
        if self._test_user_id is not None:
            headers = kwargs.get("headers")
            if headers is None:
                headers = {}
                kwargs["headers"] = headers
            headers["x-test-user-id"] = str(self._test_user_id)
        return super().request(method, url, **kwargs)


@pytest.fixture(scope="function")
def db_session():
    """Cria um banco de dados temporário em arquivo para cada teste."""
    import tempfile

    tmpdb = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    tmpdb_path = tmpdb.name
    tmpdb.close()

    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    test_engine = create_engine(f"sqlite:///{tmpdb_path}")
    Base.metadata.create_all(bind=test_engine)
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    db = TestSessionLocal()
    yield db
    db.close()
    try:
        os.unlink(tmpdb_path)
    except PermissionError:
        pass  # Windows pode bloquear arquivo até ser fechado completamente


@pytest.fixture(scope="function")
def usuario(db_session):
    """Cria um usuário de teste no banco."""
    user = User(
        email="teste@exemplo.com",
        password_hash=hash_password("senha123"),
        instagram_access_token_encrypted="token_criptografado_fake",
        instagram_account_id_encrypted="conta_criptografada_fake",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def cliente(db_session, usuario):
    """
    Cliente de teste autenticado via auth.set_test_user_id (TESTING=1).
    """
    import main as main_module
    import auth as auth_module
    original_sessionlocal = main_module.SessionLocal
    main_module.SessionLocal = lambda: db_session

    auth_module.set_test_user_id(usuario.id)
    with TestClient(app) as client:
        yield client
    auth_module.set_test_user_id(None)
    main_module.SessionLocal = original_sessionlocal


@pytest.fixture(scope="function")
def nao_autenticado(db_session):
    """Cliente de teste sem autenticação (para testar rotas protegidas)."""
    import main as main_module
    original_sessionlocal = main_module.SessionLocal
    main_module.SessionLocal = lambda: db_session

    with TestClient(app) as client:
        yield client

    main_module.SessionLocal = original_sessionlocal


@pytest.fixture
def post_agendado(db_session, usuario):
    """Cria um post agendado pertencente ao usuário de teste."""
    post = Post(
        user_id=usuario.id,
        legenda="Meu primeiro Reel agendado",
        scheduled_for=datetime(2026, 12, 1, 12, 0, 0),
        video_url=None,
        video_local=None,
        status="agendado",
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    return post


@pytest.fixture
def post_publicado(db_session, usuario):
    """Cria um post publicado pertencente ao usuário de teste."""
    post = Post(
        user_id=usuario.id,
        legenda="Post já publicado",
        scheduled_for=datetime(2026, 11, 1, 12, 0, 0),
        video_url=None,
        video_local=None,
        status="publicado",
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    return post


@pytest.fixture
def post_erro(db_session, usuario):
    """Cria um post com erro pertencente ao usuário de teste."""
    post = Post(
        user_id=usuario.id,
        legenda="Post com erro",
        scheduled_for=datetime(2026, 11, 1, 12, 0, 0),
        video_url=None,
        video_local=None,
        status="erro",
        error_message="Token expirado",
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    return post


@pytest.fixture
def post_cancelado(db_session, usuario):
    """Cria um post cancelado pertencente ao usuário de teste."""
    post = Post(
        user_id=usuario.id,
        legenda="Post cancelado",
        scheduled_for=datetime(2026, 11, 1, 12, 0, 0),
        video_url=None,
        video_local=None,
        status="cancelado",
    )
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)
    return post


@pytest.fixture
def video_teste():
    """Cria um arquivo de vídeo fictício para testes de upload."""
    import tempfile

    tmpfile = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
    tmpfile.write(b"\x00\x00\x00\x20ftypmp42\x00\x00\x00\x00")
    tmpfile.close()
    yield tmpfile.name
    try:
        os.unlink(tmpfile.name)
    except PermissionError:
        pass
