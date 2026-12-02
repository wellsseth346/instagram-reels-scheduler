"""
TESTE DE PUBLICAÇÃO NO INSTAGRAM (etapa 2)

Este script testa se a API do Instagram funciona antes de construir a tela.
Ele publica 1 Reel usando um vídeo que já esteja na internet (link HTTPS público).

COMO USAR:
1. Copie .env.example para .env e preencha com seus dados reais.
2. Instale as bibliotecas: pip install -r requirements.txt
3. Rode: python test_instagram.py

O script vai:
  a) Criar um "container" de mídia no Instagram (media_type=REELS)
  b) Consultar o status até o vídeo ficar pronto (status_code = FINISHED)
  c) Publicar o Reel de verdade (media_publish)
"""

import os
import sys
import time
import json
import requests
from dotenv import load_dotenv

# Carrega variáveis do arquivo .env
load_dotenv()

APP_ID = os.getenv("APP_ID")
APP_SECRET = os.getenv("APP_SECRET")
INSTAGRAM_ACCOUNT_ID = os.getenv("INSTAGRAM_ACCOUNT_ID")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")

# Versão da API do Instagram Graph API (verificar na documentação da Meta)
API_VERSION = "v22.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"


def validar_credenciais():
    """Verifica se todas as credenciais estão preenchidas."""
    faltando = []
    if not APP_ID:
        faltando.append("APP_ID")
    if not APP_SECRET:
        faltando.append("APP_SECRET")
    if not INSTAGRAM_ACCOUNT_ID:
        faltando.append("INSTAGRAM_ACCOUNT_ID")
    if not ACCESS_TOKEN:
        faltando.append("ACCESS_TOKEN")

    if faltando:
        print("ERRO: credenciais faltando no arquivo .env:")
        for item in faltando:
            print(f"  - {item}")
        print("\nCopie .env.example para .env e preencha com seus dados.")
        sys.exit(1)


def criar_container_video(video_url, legenda):
    """
    Etapa A: Cria um container de mídia no Instagram.
    O Instagram baixa o vídeo do link público e prepara para publicar.
    """
    url = f"{BASE_URL}/{INSTAGRAM_ACCOUNT_ID}/media"
    dados = {
        "media_type": "REELS",
        "video_url": video_url,
        "caption": legenda,
        "access_token": ACCESS_TOKEN,
    }

    print(f"\n[1/3] Criando container no Instagram...")
    print(f"   Vídeo: {video_url}")
    print(f"   Legenda: {legenda}")

    resposta = requests.post(url, data=dados, timeout=30)
    print(f"   Resposta da API: HTTP {resposta.status_code}")

    if resposta.status_code != 200:
        print(f"   ERRO ao criar container:")
        print(json.dumps(resposta.json(), indent=2, ensure_ascii=False))
        return None

    dados_json = resposta.json()
    container_id = dados_json.get("id")
    print(f"   Container criado com ID: {container_id}")
    return container_id


def consultar_status(container_id):
    """
    Etapa B: Consulta o status do container até ficar pronto.
    O Instagram processa o vídeo e pode demorar alguns segundos.
    """
    url = f"{BASE_URL}/{container_id}"
    params = {
        "fields": "status_code",
        "access_token": ACCESS_TOKEN,
    }

    print(f"\n[2/3] Aguardando o Instagram processar o vídeo...")
    tentativas = 0
    max_tentativas = 30  # até 30 tentativas × 5 segundos = 2,5 minutos

    while tentativas < max_tentativas:
        resposta = requests.get(url, params=params, timeout=30)
        if resposta.status_code != 200:
            print(f"   ERRO ao consultar status: HTTP {resposta.status_code}")
            print(json.dumps(resposta.json(), indent=2, ensure_ascii=False))
            return False

        dados = resposta.json()
        status = dados.get("status_code")

        if status == "FINISHED":
            print(f"   Vídeo processado com sucesso! Status: {status}")
            return True
        elif status == "ERROR":
            print(f"   ERRO no processamento do Instagram.")
            print(json.dumps(dados, indent=2, ensure_ascii=False))
            return False
        else:
            # status pode ser "IN_PROGRESS" ou "FINISHED"
            tentativas += 1
            print(f"   Tentativa {tentativas}/{max_tentativas}: status = {status}")
            time.sleep(5)

    print(f"   Tempo esgotado. O vídeo não ficou pronto a tempo.")
    return False


def publicar_reel(container_id):
    """
    Etapa C: Publica o Reel de verdade no Instagram.
    """
    url = f"{BASE_URL}/{INSTAGRAM_ACCOUNT_ID}/media_publish"
    dados = {
        "creation_id": container_id,
        "access_token": ACCESS_TOKEN,
    }

    print(f"\n[3/3] Publicando o Reel no Instagram...")

    resposta = requests.post(url, data=dados, timeout=30)
    print(f"   Resposta da API: HTTP {resposta.status_code}")

    if resposta.status_code != 200:
        print(f"   ERRO ao publicar:")
        print(json.dumps(resposta.json(), indent=2, ensure_ascii=False))
        return False

    dados_json = resposta.json()
    print(f"   Reel publicado com sucesso!")
    print(f"   ID da publicação: {dados_json.get('id')}")
    return True


def main():
    print("=" * 60)
    print("TESTE DE PUBLICAÇÃO DE REEL NO INSTAGRAM")
    print("=" * 60)

    validar_credenciais()

    # ----- CONFIGURAÇÃO DO TESTE -----
    # ⚠️ IMPORTANTE: Para Reels, o vídeo deve ser:
    #   - Formato MP4 ou MOV
    #   - Proporção 9:16 (vertical, como stories do Instagram)
    #   - No máximo 90 segundos
    #   - Link HTTPS público (acessível pelos servidores do Instagram)
    #
    # O vídeo BigBuckBunny é paisagem (16:9) e pode não funcionar para Reels.
    # Se possível, use um vídeo vertical (celular) hospedado em link público.
    
    VIDEO_URL = input("\nCole aqui o link HTTPS público do vídeo (ou Enter para usar vídeo de teste): ").strip()
    if not VIDEO_URL:
        VIDEO_URL = "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4"
        print(f"   Usando vídeo de teste: {VIDEO_URL}")
        print(f"   ⚠️  Este vídeo é paisagem (16:9). Pode não funcionar para Reels.")
    
    LEGENDA = input("Legenda do Reel (ou Enter para padrão): ").strip()
    if not LEGENDA:
        LEGENDA = "Reel de teste publicado via Instagram Graph API 🎬"

    print(f"\nVídeo: {VIDEO_URL}")
    print(f"Legenda: {LEGENDA}")
    print("\nAtenção: este é um teste real. Um Reel será publicado no seu Instagram.")
    confirmar = input("\nDeseja continuar? (s/N): ").strip().lower()
    if confirmar != "s":
        print("Teste cancelado.")
        sys.exit(0)

    # Etapa A
    container_id = criar_container_video(VIDEO_URL, LEGENDA)
    if not container_id:
        print("\nFALHA na etapa A. Verifique suas credenciais e o link do vídeo.")
        sys.exit(1)

    # Etapa B
    pronto = consultar_status(container_id)
    if not pronto:
        print("\nFALHA na etapa B. O vídeo não foi processado pelo Instagram.")
        print("\nPossíveis causas:")
        print("  - O vídeo não está no formato vertical (9:16) exigido pelo Reels")
        print("  - O link do vídeo não é acessível pelos servidores do Instagram")
        print("  - O vídeo é muito longo (máximo 90 segundos para Reels)")
        print("  - O token não tem permissão instagram_content_publish")
        sys.exit(1)

    # Etapa C
    publicado = publicar_reel(container_id)
    if not publicado:
        print("\nFALHA na etapa C. O Reel não foi publicado.")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("SUCESSO! O Reel foi publicado no Instagram.")
    print("=" * 60)


if __name__ == "__main__":
    main()
