"""
instagram_api.py — Fala com a API oficial do Instagram Graph API.

Funções:
- criar_container(video_url, legenda, access_token, account_id): cria o container de mídia (REELS)
- consultar_status(container_id, access_token): espera o vídeo ficar pronto
- publicar_reel(container_id, access_token, account_id): publica de verdade
- publicar_reel_completo(video_url, legenda, access_token, account_id): faz as 3 etapas acima

Se access_token e account_id não forem fornecidos, cai de volta nas variáveis
de ambiente ACCESS_TOKEN e INSTAGRAM_ACCOUNT_ID (comportamento legado).
"""

import os
import time
import requests
from dotenv import load_dotenv
from crypto import decrypt

load_dotenv()

API_VERSION = "v22.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"


def _resolve_token(access_token: str | None) -> str:
    """Resolve o token: parâmetro > variável de ambiente."""
    if access_token:
        return access_token
    return os.getenv("ACCESS_TOKEN", "")


def _resolve_account_id(account_id: str | None) -> str:
    """Resolve o ID da conta: parâmetro > variável de ambiente."""
    if account_id:
        return account_id
    return os.getenv("INSTAGRAM_ACCOUNT_ID", "")


def criar_container(video_url, legenda, access_token: str | None = None, account_id: str | None = None):
    """Etapa A: cria container no Instagram."""
    token = _resolve_token(access_token)
    acc_id = _resolve_account_id(account_id)
    url = f"{BASE_URL}/{acc_id}/media"
    dados = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": legenda,
        "access_token": token,
    }
    resposta = requests.post(url, data=dados, timeout=30)
    if resposta.status_code != 200:
        raise Exception(f"Erro ao criar container: {resposta.text}")
    return resposta.json().get("id")


def consultar_status(container_id, access_token: str | None = None, max_tentativas=30):
    """Etapa B: consulta status até ficar pronto."""
    token = _resolve_token(access_token)
    url = f"{BASE_URL}/{container_id}"
    params = {"fields": "status_code", "access_token": token}

    for tentativa in range(max_tentativas):
        resposta = requests.get(url, params=params, timeout=30)
        if resposta.status_code != 200:
            raise Exception(f"Erro ao consultar status: {resposta.text}")

        status = resposta.json().get("status_code")
        if status == "FINISHED":
            return True
        if status == "ERROR":
            raise Exception(f"Instagram rejeitou o vídeo: {resposta.text}")
        time.sleep(5)

    raise Exception("Tempo esgotado: vídeo não ficou pronto")


def publicar_reel(container_id, access_token: str | None = None, account_id: str | None = None):
    """Etapa C: publica o Reel."""
    token = _resolve_token(access_token)
    acc_id = _resolve_account_id(account_id)
    url = f"{BASE_URL}/{acc_id}/media_publish"
    dados = {
        "creation_id": container_id,
        "access_token": token,
    }
    resposta = requests.post(url, data=dados, timeout=30)
    if resposta.status_code != 200:
        raise Exception(f"Erro ao publicar: {resposta.text}")
    return resposta.json().get("id")


def publicar_reel_completo(video_url, legenda, access_token: str | None = None, account_id: str | None = None):
    """Faz as 3 etapas: cria container, aguarda, publica."""
    container_id = criar_container(video_url, legenda, access_token, account_id)
    consultar_status(container_id, access_token)
    return publicar_reel(container_id, access_token, account_id)
