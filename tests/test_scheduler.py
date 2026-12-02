"""
test_scheduler.py — Testes do agendador automático (multiusuário).

Testa:
- Busca de posts vencidos
- Processamento de post com vídeo local
- Publicação de post vencido com credenciais do usuário
- Tratamento de erro na publicação
- Post sem credenciais é marcado como erro
"""

from datetime import datetime, timedelta
from unittest.mock import patch

from models import Post, User
from auth import hash_password


def _criar_usuario_com_credenciais(db_session):
    """Cria um usuário com credenciais fake (serão descriptografadas via mock)."""
    user = User(
        email="scheduler@exemplo.com",
        password_hash=hash_password("senha123"),
        instagram_access_token_encrypted="token_fake",
        instagram_account_id_encrypted="conta_fake",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


class TestProcessarPostsVencidos:
    """Testes para o agendador de posts vencidos."""

    def test_post_vencido_nao_existe(self, db_session):
        """Verifica que não há posts para publicar quando não há posts vencidos."""
        from scheduler import processar_posts_vencidos

        processar_posts_vencidos(db_session)

        posts = db_session.query(Post).all()
        assert len(posts) == 0

    def test_post_agendado_futuro_nao_publica(self, db_session):
        """Verifica que post agendado para o futuro não é publicado."""
        from scheduler import processar_posts_vencidos

        post_futuro = Post(
            user_id=1,
            legenda="Post futuro",
            scheduled_for=datetime.now() + timedelta(days=10),
            video_url="https://exemplo.com/video.mp4",
            status="agendado",
        )
        db_session.add(post_futuro)
        db_session.commit()

        processar_posts_vencidos(db_session)

        post = db_session.query(Post).filter_by(id=post_futuro.id).first()
        assert post.status == "agendado"  # Não deve ter sido publicado

    def test_post_vencido_publicado(self, db_session):
        """Verifica que post vencido é publicado com credenciais do usuário."""
        from scheduler import processar_posts_vencidos

        usuario = _criar_usuario_com_credenciais(db_session)

        post_vencido = Post(
            user_id=usuario.id,
            legenda="Post vencido",
            scheduled_for=datetime.now() - timedelta(days=1),
            video_url="https://exemplo.com/video.mp4",
            status="agendado",
        )
        db_session.add(post_vencido)
        db_session.commit()

        with patch(
            "scheduler.publicar_reel_completo", return_value="reel_123"
        ), patch("scheduler.decrypt", return_value="token_valido"):
            processar_posts_vencidos(db_session)

        post = db_session.query(Post).filter_by(id=post_vencido.id).first()
        assert post.status == "publicado"
        assert post.error_message is None

    def test_post_erro_publicacao(self, db_session):
        """Verifica tratamento de erro na publicação."""
        from scheduler import processar_posts_vencidos

        usuario = _criar_usuario_com_credenciais(db_session)

        post_vencido = Post(
            user_id=usuario.id,
            legenda="Post com erro",
            scheduled_for=datetime.now() - timedelta(days=1),
            video_url="https://exemplo.com/video.mp4",
            status="agendado",
        )
        db_session.add(post_vencido)
        db_session.commit()

        with patch(
            "scheduler.publicar_reel_completo",
            side_effect=Exception("Token expirado"),
        ), patch("scheduler.decrypt", return_value="token_valido"):
            processar_posts_vencidos(db_session)

        post = db_session.query(Post).filter_by(id=post_vencido.id).first()
        assert post.status == "erro"
        assert "Token expirado" in post.error_message

    def test_video_local_convertido_antes_publicar(self, db_session):
        """Verifica que vídeo local é convertido antes de publicar."""
        from scheduler import processar_posts_vencidos
        import os
        import tempfile

        usuario = _criar_usuario_com_credenciais(db_session)

        tmp_video = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        tmp_video.write(b"\x00\x00\x00\x20fake_video")
        tmp_video.close()

        post_vencido = Post(
            user_id=usuario.id,
            legenda="Vídeo local",
            scheduled_for=datetime.now() - timedelta(days=1),
            video_local=tmp_video.name,
            video_url=None,
            status="agendado",
        )
        db_session.add(post_vencido)
        db_session.commit()

        with patch(
            "scheduler.converter_para_reels", return_value=True
        ), patch(
            "scheduler.publicar_reel_completo", return_value="reel_456"
        ), patch("scheduler.decrypt", return_value="token_valido"):
            processar_posts_vencidos(db_session)

        post = db_session.query(Post).filter_by(id=post_vencido.id).first()
        assert post.status == "publicado"

        # Limpa arquivo temporário
        os.unlink(tmp_video.name)

    def test_conversao_video_falha(self, db_session):
        """Verifica erro quando conversão de vídeo falha."""
        from scheduler import processar_posts_vencidos

        usuario = _criar_usuario_com_credenciais(db_session)

        post_vencido = Post(
            user_id=usuario.id,
            legenda="Vídeo com erro",
            scheduled_for=datetime.now() - timedelta(days=1),
            video_local="arquivo_inexistente.mp4",
            video_url=None,
            status="agendado",
        )
        db_session.add(post_vencido)
        db_session.commit()

        with patch(
            "scheduler.converter_para_reels", return_value=False
        ), patch("scheduler.decrypt", return_value="token_valido"):
            processar_posts_vencidos(db_session)

        post = db_session.query(Post).filter_by(id=post_vencido.id).first()
        assert post.status == "erro"
        assert "Falha ao converter" in post.error_message

    def test_post_sem_credenciais_marcado_erro(self, db_session):
        """Verifica que post de usuário sem credenciais é marcado como erro."""
        from scheduler import processar_posts_vencidos

        # Usuário sem credenciais
        user_sem_cred = User(
            email="semcred@exemplo.com",
            password_hash=hash_password("senha123"),
        )
        db_session.add(user_sem_cred)
        db_session.commit()

        post_vencido = Post(
            user_id=user_sem_cred.id,
            legenda="Sem credenciais",
            scheduled_for=datetime.now() - timedelta(days=1),
            video_url="https://exemplo.com/video.mp4",
            status="agendado",
        )
        db_session.add(post_vencido)
        db_session.commit()

        processar_posts_vencidos(db_session)

        post = db_session.query(Post).filter_by(id=post_vencido.id).first()
        assert post.status == "erro"
        assert "credenciais" in post.error_message.lower()

    def test_isolamento_usuario_scheduler(self, db_session):
        """Verifica que o scheduler só publica posts do usuário com credenciais."""
        from scheduler import processar_posts_vencidos

        usuario = _criar_usuario_com_credenciais(db_session)

        # Post do usuário com credenciais
        post_com_cred = Post(
            user_id=usuario.id,
            legenda="Com credenciais",
            scheduled_for=datetime.now() - timedelta(days=1),
            video_url="https://exemplo.com/video.mp4",
            status="agendado",
        )
        db_session.add(post_com_cred)

        # Post sem user_id (órfão)
        post_orfao = Post(
            user_id=None,
            legenda="Órfão",
            scheduled_for=datetime.now() - timedelta(days=1),
            video_url="https://exemplo.com/video.mp4",
            status="agendado",
        )
        db_session.add(post_orfao)
        db_session.commit()

        with patch(
            "scheduler.publicar_reel_completo", return_value="reel_ok"
        ), patch("scheduler.decrypt", return_value="token_valido"):
            processar_posts_vencidos(db_session)

        # Post com credenciais deve ser publicado
        p1 = db_session.query(Post).filter_by(id=post_com_cred.id).first()
        assert p1.status == "publicado"

        # Post órfão (sem user_id) não tem usuário, então não tem credenciais -> erro
        p2 = db_session.query(Post).filter_by(id=post_orfao.id).first()
        assert p2.status == "erro"
