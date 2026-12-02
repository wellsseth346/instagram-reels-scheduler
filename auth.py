"""
auth.py — Autenticação e sessão de usuário.

- Hash de senha com bcrypt.
- Sessão via cookie assinado com HMAC (stdlib: hmac, hashlib, base64, json).
  Cookie com httpOnly, SameSite=Lax, Secure (ajustável via SESSION_COOKIE_SECURE).
- Rate limit simples em memória por IP (máx. 5 tentativas em 5 minutos) no login.
- Dependência get_current_user(request) que lê o cookie e retorna o User ou None.
"""

import base64
import hashlib
import hmac
import json
import os
import time
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from fastapi import Request
from sqlalchemy.orm import Session

from models import User, Post
from database import SessionLocal


# ---------------------------------------------------------------------------
# Senha
# ---------------------------------------------------------------------------

def hash_password(password: str) -> str:
    """Retorna o hash bcrypt de uma senha."""
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se a senha pura confere com o hash bcrypt."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Sessão (cookie assinado com HMAC)
# ---------------------------------------------------------------------------

SESSION_SECRET = os_getenv = __import__("os").getenv("SESSION_SECRET")
if not SESSION_SECRET:
    raise RuntimeError(
        "SESSION_SECRET não definida. "
        "Gere com: python -c \"import secrets; print(secrets.token_hex(32))\""
    )


def _sign(data: str) -> str:
    """Assina uma string com HMAC-SHA256 usando SESSION_SECRET."""
    return hmac.new(
        SESSION_SECRET.encode("utf-8"), data.encode("utf-8"), hashlib.sha256
    ).hexdigest()


def create_session_token(user_id: int) -> str:
    """
    Cria um token de sessão assinado.

    Formato base64url: <payload_json>.<signature>
    Payload contém user_id e expiração (7 dias).
    """
    expires = datetime.now(timezone.utc) + timedelta(days=7)
    payload = {
        "user_id": user_id,
        "exp": expires.isoformat(),
    }
    payload_json = json.dumps(payload, separators=(",", ":"))
    payload_b64 = base64.urlsafe_b64encode(payload_json.encode()).rstrip(b"=").decode()
    signature = _sign(payload_json)
    return f"{payload_b64}.{signature}"


def validate_session_token(token: str) -> Optional[int]:
    """
    Valida o token de sessão e retorna o user_id se válido, ou None.
    """
    if not token or "." not in token:
        return None
    try:
        payload_b64, signature = token.rsplit(".", 1)
        # Restaura padding base64url
        padding = 4 - len(payload_b64) % 4
        if padding != 4:
            payload_b64 += "=" * padding
        payload_json = base64.urlsafe_b64decode(payload_b64).decode("utf-8")
        payload = json.loads(payload_json)

        # Verifica assinatura
        expected_sig = _sign(payload_json)
        if not hmac.compare_digest(signature, expected_sig):
            return None

        # Verifica expiração
        exp = datetime.fromisoformat(payload["exp"])
        if datetime.now(timezone.utc) > exp:
            return None

        return int(payload["user_id"])
    except Exception:
        return None


def _get_session_local():
    """Retorna uma sessão do banco, preferindo o SessionLocal patchado em main (para testes)."""
    try:
        from main import SessionLocal as main_sessionlocal
        return main_sessionlocal()
    except Exception:
        return SessionLocal()


def get_current_user(request: Request) -> Optional[User]:
    """
    Lê o cookie de sessão e retorna o User autenticado, ou None.
    Suporta _TEST_USER_ID para ambiente de teste (TESTING=1).
    """
    # Suporte a teste via _TEST_USER_ID (apenas quando TESTING=1)
    if os.getenv("TESTING") == "1" and _TEST_USER_ID is not None:
        try:
            db = _get_session_local()
            try:
                return db.query(User).filter(User.id == int(_TEST_USER_ID)).first()
            finally:
                db.close()
        except Exception:
            return None

    token = request.cookies.get("session_token")
    if not token:
        return None
    user_id = validate_session_token(token)
    if user_id is None:
        return None
    db = _get_session_local()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        return user
    finally:
        db.close()


def set_session_cookie(response, user_id: int) -> None:
    """Define o cookie de sessão na resposta."""
    token = create_session_token(user_id)
    secure = __import__("os").getenv("SESSION_COOKIE_SECURE", "false").lower() == "true"
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=secure,
        max_age=7 * 24 * 60 * 60,  # 7 dias
        path="/",
    )


def clear_session_cookie(response) -> None:
    """Remove o cookie de sessão."""
    response.delete_cookie(key="session_token", path="/")


# ---------------------------------------------------------------------------
# Rate limit no login (memória, por IP)
# ---------------------------------------------------------------------------

_LOGIN_ATTEMPTS: dict[str, list[float]] = {}
_RATE_LIMIT_MAX = 5
_RATE_LIMIT_WINDOW = 300  # 5 minutos


def check_rate_limit(ip: str) -> bool:
    """
    Retorna True se o IP está permitido a tentar login, False se excedeu o limite.
    """
    now = time.time()
    attempts = _LOGIN_ATTEMPTS.get(ip, [])
    # Remove tentativas fora da janela
    attempts = [t for t in attempts if now - t < _RATE_LIMIT_WINDOW]
    if len(attempts) >= _RATE_LIMIT_MAX:
        _LOGIN_ATTEMPTS[ip] = attempts
        return False
    attempts.append(now)
    _LOGIN_ATTEMPTS[ip] = attempts
    return True


def clear_rate_limit(ip: str) -> None:
    """Limpa o contador de tentativas de um IP (login bem-sucedido)."""
    _LOGIN_ATTEMPTS.pop(ip, None)


# ---------------------------------------------------------------------------
# Variável para injeção de usuário em ambiente de teste (TESTING=1)
# Definida pelo conftest.py via auth.set_test_user_id()
# ---------------------------------------------------------------------------
_TEST_USER_ID: Optional[int] = None


def set_test_user_id(user_id: Optional[int]) -> None:
    """Define o ID do usuário para testes (apenas quando TESTING=1)."""
    global _TEST_USER_ID
    _TEST_USER_ID = user_id


# ---------------------------------------------------------------------------
# Dependência FastAPI (para uso com Depends e dependency_overrides em testes)
# ---------------------------------------------------------------------------
async def get_current_user_dep(request: Request) -> Optional[User]:
    """Dependência FastAPI que retorna o usuário autenticado ou None."""
    return get_current_user(request)
