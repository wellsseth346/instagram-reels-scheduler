"""
crypto.py — Criptografia simétrica para credenciais de usuário.

Usa AES-256-GCM (authenticated encryption) para criptografar tokens e
credenciais do Instagram antes de salvar no banco de dados.

A chave deve vir da variável de ambiente ENCRYPTION_KEY (base64url, 32 bytes).
Nunca salve credenciais em texto puro. Nunca devolva o valor completo ao
frontend; mostre apenas mascarado.
"""

import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def _get_key() -> bytes:
    """
    Retorna a chave de criptografia a partir de ENCRYPTION_KEY.

    A variável deve conter 32 bytes codificados em base64url.
    """
    raw = os.getenv("ENCRYPTION_KEY")
    if not raw:
        raise RuntimeError(
            "ENCRYPTION_KEY não definida. "
            "Gere com: python -c \"import secrets, base64; "
            "print(base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())\""
        )
    try:
        key = base64.urlsafe_b64decode(raw + "==")  # padding opcional
    except Exception:
        key = base64.urlsafe_b64decode(raw)
    if len(key) != 32:
        raise RuntimeError("ENCRYPTION_KEY deve conter exatamente 32 bytes (base64url).")
    return key


def encrypt(plaintext: str) -> str:
    """
    Criptografa uma string e retorna o ciphertext codificado em base64url.

    Formato: <nonce_12_bytes>_<ciphertext>
    """
    if not plaintext:
        return ""
    key = _get_key()
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    payload = nonce + ciphertext
    return base64.urlsafe_b64encode(payload).rstrip(b"=").decode("ascii")


def decrypt(ciphertext_b64: str) -> str:
    """
    Descriptografa um ciphertext em base64url e retorna a string original.

    Retorna string vazia se o ciphertext estiver vazio.
    """
    if not ciphertext_b64:
        return ""
    key = _get_key()
    aesgcm = AESGCM(key)
    # Restaura padding base64url
    padding = 4 - len(ciphertext_b64) % 4
    if padding != 4:
        ciphertext_b64 += "=" * padding
    payload = base64.urlsafe_b64decode(ciphertext_b64)
    nonce = payload[:12]
    ct = payload[12:]
    plaintext = aesgcm.decrypt(nonce, ct, None)
    return plaintext.decode("utf-8")


def mask(value: str, visible: int = 4) -> str:
    """
    Retorna uma versão mascarada do valor para exibição no frontend.

    Exemplo: "••••1234"
    """
    if not value:
        return ""
    if len(value) <= visible:
        return "•" * len(value)
    return "•" * (len(value) - visible) + value[-visible:]
