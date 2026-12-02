"""
scheduler.py — O "relógio" do aplicativo.

Roda a cada minuto, busca posts com status "agendado" cuja hora já chegou,
converte o vídeo com ffmpeg e publica no Instagram usando as credenciais
do dono de cada post (isolamento multiusuário).
"""

import time
import os
import sys
from datetime import datetime

# Adiciona a pasta atual ao path para importar os módulos locais
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine
from models import Base, Post, User
from ffmpeg_helper import converter_para_reels
from instagram_api import publicar_reel_completo
from crypto import decrypt

# Cria as tabelas se ainda não existirem
Base.metadata.create_all(bind=engine)


def processar_posts_vencidos(db_session=None):
    """Busca posts agendados que já chegaram a hora e publica usando as credenciais do dono."""
    if db_session is None:
        db = SessionLocal()
        fechar_db = True
    else:
        db = db_session
        fechar_db = False
    try:
        agora = datetime.now()
        posts = db.query(Post).filter(
            Post.status == "agendado",
            Post.scheduled_for <= agora,
        ).all()

        for post in posts:
            print(f"[{agora}] Publicando post ID {post.id}...")

            post.status = "publicando"
            db.commit()

            try:
                # Busca o dono do post e suas credenciais
                usuario = None
                if post.user_id:
                    usuario = db.query(User).filter(User.id == post.user_id).first()

                token = None
                account_id = None
                if usuario:
                    token = decrypt(usuario.instagram_access_token_encrypted or "")
                    account_id = decrypt(usuario.instagram_account_id_encrypted or "")

                if not token or not account_id:
                    raise Exception(
                        "Usuário não salvou credenciais do Instagram em Configurações."
                    )

                # Se tem vídeo local, converte primeiro
                video_publico = post.video_url
                if post.video_local and not post.video_url:
                    caminho_convertido = post.video_local.replace(".mp4", "_reels.mp4")
                    ok = converter_para_reels(post.video_local, caminho_convertido)
                    if not ok:
                        raise Exception("Falha ao converter vídeo com ffmpeg")

                    # Gera URL pública para o Instagram baixar
                    # O Instagram exige HTTPS público. Em produção, use um domínio real com HTTPS.
                    nome_arquivo = os.path.basename(caminho_convertido)
                    video_publico = f"http://localhost:8000/videos/{nome_arquivo}"
                    # TODO: Substituir por URL pública HTTPS real (ex: https://seu-dominio.com/videos/{nome_arquivo})

                # Publica no Instagram com as credenciais do dono do post
                reel_id = publicar_reel_completo(
                    video_publico, post.legenda,
                    access_token=token,
                    account_id=account_id,
                )

                post.status = "publicado"
                post.error_message = None
                print(f"[{agora}] Post ID {post.id} publicado! Reel ID: {reel_id}")

            except Exception as e:
                post.status = "erro"
                post.error_message = str(e)
                print(f"[{agora}] Erro no post ID {post.id}: {e}")

            db.commit()
    finally:
        if fechar_db:
            db.close()


def iniciar_scheduler():
    """Inicia o loop do agendador (roda para sempre)."""
    print("Scheduler iniciado. Rodando a cada minuto...")
    while True:
        try:
            processar_posts_vencidos()
        except Exception as e:
            print(f"Erro no scheduler: {e}")
        time.sleep(60)  # espera 1 minuto


if __name__ == "__main__":
    iniciar_scheduler()
