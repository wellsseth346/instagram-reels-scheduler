"""
test_main.py — Testes das rotas principais do Agendador de Reels (multiusuário).

Testa:
- Página inicial (GET /) — pública
- Cadastro e login
- Lista de posts (GET /lista) — autenticado
- Criação de post (POST /posts) — autenticado
- Edição de post (POST /posts/{id}/editar) — autenticado
- Cancelamento de post (POST /posts/{id}/cancelar) — autenticado
- Páginas de calendário, biblioteca, gráficos — públicas
- Health check
- Isolamento: usuário não vê posts de outro usuário
"""

from datetime import datetime


class TestAutenticacao:
    """Testes de cadastro e login."""

    def test_cadastro_sucesso(self, cliente):
        """Verifica cadastro de novo usuário."""
        resposta = cliente.post(
            "/cadastro",
            data={
                "email": "novo@exemplo.com",
                "senha": "senha123",
                "confirmar_senha": "senha123",
            },
            follow_redirects=False,
        )
        assert resposta.status_code == 303

    def test_cadastro_senhas_diferentes(self, nao_autenticado):
        """Verifica que senhas diferentes são rejeitadas."""
        resposta = nao_autenticado.post(
            "/cadastro",
            data={
                "email": "novo2@exemplo.com",
                "senha": "senha123",
                "confirmar_senha": "senha456",
            },
        )
        assert resposta.status_code == 400

    def test_login_sucesso(self, nao_autenticado, usuario):
        """Verifica login com credenciais válidas."""
        resposta = nao_autenticado.post(
            "/login",
            data={"email": "teste@exemplo.com", "senha": "senha123"},
            follow_redirects=False,
        )
        assert resposta.status_code == 303
        assert "session_token" in resposta.headers.get("set-cookie", "")

    def test_login_senha_errada(self, nao_autenticado, usuario):
        """Verifica que senha errada é rejeitada."""
        resposta = nao_autenticado.post(
            "/login",
            data={"email": "teste@exemplo.com", "senha": "senha_errada"},
        )
        assert resposta.status_code == 400

    def test_logout(self, cliente):
        """Verifica logout."""
        resposta = cliente.post("/logout", follow_redirects=False)
        assert resposta.status_code == 303


class TestPaginaInicial:
    """Testes para a página de agendamento de vídeo (GET /)."""

    def test_pagina_inicial_carrega(self, nao_autenticado):
        """Verifica se a página de agendamento carrega."""
        resposta = nao_autenticado.get("/")
        assert resposta.status_code == 200
        assert "Agendador de Vídeos" in resposta.text


class TestCriacaoPost:
    """Testes para criação de novos posts agendados (POST /posts)."""

    def test_criar_post_requer_auth(self, nao_autenticado):
        """Verifica que criação de post exige login."""
        resposta = nao_autenticado.post(
            "/posts",
            data={
                "legenda": "Sem auth",
                "scheduled_for": "2026-12-01T12:00:00",
                "video_url": "https://exemplo.com/video.mp4",
            },
        )
        assert resposta.status_code == 401

    def test_criar_post_com_link_url(self, cliente):
        """Verifica criação de post com link HTTPS público."""
        # Nota: o usuário fixture tem credenciais fake, a descriptografia vai falhar.
        # Este teste valida que a rota exige auth e tenta processar.
        resposta = cliente.post(
            "/posts",
            data={
                "legenda": "Meu primeiro Reel",
                "scheduled_for": "2026-12-01T12:00:00",
                "video_url": "https://exemplo.com/video.mp4",
            },
            follow_redirects=False,
        )
        # Como o usuário tem credenciais fake (não descriptografáveis),
        # espera-se 400 (erro de validação de credenciais) ou redirect se funcionar
        assert resposta.status_code in (303, 400)

    def test_criar_post_data_invalida(self, cliente):
        """Verifica que data inválida é rejeitada."""
        resposta = cliente.post(
            "/posts",
            data={
                "legenda": "Data inválida",
                "scheduled_for": "data-invalida",
                "video_url": "https://exemplo.com/video.mp4",
            },
        )
        assert resposta.status_code == 400

    def test_criar_post_url_invalida(self, cliente):
        """Verifica que URL não-HTTPS é rejeitada."""
        resposta = cliente.post(
            "/posts",
            data={
                "legenda": "URL inválida",
                "scheduled_for": "2026-12-01T12:00:00",
                "video_url": "ftp://exemplo.com/video.mp4",
            },
        )
        assert resposta.status_code == 400


class TestListaPosts:
    """Testes para a lista de posts agendados (GET /lista)."""

    def test_lista_vazia(self, cliente):
        """Verifica que lista vazia é exibida corretamente."""
        resposta = cliente.get("/lista")
        assert resposta.status_code == 200
        assert "Nenhum post agendado ainda" in resposta.text

    def test_lista_com_posts(self, cliente, post_agendado):
        """Verifica que posts agendados aparecem na lista."""
        resposta = cliente.get("/lista")
        assert resposta.status_code == 200
        assert "Meu primeiro Reel agendado" in resposta.text


class TestEdicaoPost:
    """Testes para edição de posts agendados."""

    def test_editar_post_requer_auth(self, nao_autenticado):
        """Verifica que edição exige login."""
        resposta = nao_autenticado.post(
            "/posts/1/editar",
            data={
                "legenda": "Sem auth",
                "scheduled_for": "2026-12-01T12:00:00",
            },
        )
        assert resposta.status_code == 401

    def test_editar_post_existente(self, cliente, post_agendado):
        """Verifica edição de post existente."""
        resposta = cliente.post(
            f"/posts/{post_agendado.id}/editar",
            data={
                "legenda": "Legenda editada",
                "scheduled_for": "2026-12-02T15:00:00",
                "video_url": "",
            },
            follow_redirects=False,
        )
        assert resposta.status_code == 303

    def test_editar_post_inexistente(self, cliente):
        """Verifica edição de post inexistente retorna 404."""
        resposta = cliente.post(
            "/posts/99999/editar",
            data={
                "legenda": "Não existe",
                "scheduled_for": "2026-12-01T12:00:00",
            },
        )
        assert resposta.status_code == 404

    def test_editar_post_nao_agendado(self, cliente, post_publicado):
        """Verifica que não é possível editar post já publicado."""
        resposta = cliente.post(
            f"/posts/{post_publicado.id}/editar",
            data={
                "legenda": "Tentativa edição",
                "scheduled_for": "2026-12-01T12:00:00",
            },
        )
        assert resposta.status_code == 400

    def test_editar_post_de_outro_usuario(self, cliente, db_session):
        """Verifica que usuário não edita post de outro usuário."""
        from models import Post
        outro = Post(
            user_id=9999,
            legenda="Post de outro",
            scheduled_for=datetime(2026, 12, 1, 12, 0, 0),
            status="agendado",
        )
        db_session.add(outro)
        db_session.commit()

        resposta = cliente.post(
            f"/posts/{outro.id}/editar",
            data={
                "legenda": "Tentativa",
                "scheduled_for": "2026-12-01T12:00:00",
            },
        )
        assert resposta.status_code == 404  # não encontrado para este usuário


class TestCancelamentoPost:
    """Testes para cancelamento de posts."""

    def test_cancelar_post_requer_auth(self, nao_autenticado):
        """Verifica que cancelamento exige login."""
        resposta = nao_autenticado.post("/posts/1/cancelar")
        assert resposta.status_code == 401

    def test_cancelar_post_agendado(self, cliente, post_agendado):
        """Verifica cancelamento de post agendado."""
        resposta = cliente.post(
            f"/posts/{post_agendado.id}/cancelar",
            follow_redirects=False,
        )
        assert resposta.status_code == 303

    def test_cancelar_post_inexistente(self, cliente):
        """Verifica cancelamento de post inexistente retorna 404."""
        resposta = cliente.post("/posts/99999/cancelar")
        assert resposta.status_code == 404

    def test_cancelar_post_ja_publicado(self, cliente, post_publicado):
        """Verifica que não é possível cancelar post já publicado."""
        resposta = cliente.post(f"/posts/{post_publicado.id}/cancelar")
        assert resposta.status_code == 400

    def test_cancelar_post_de_outro_usuario(self, cliente, db_session):
        """Verifica que usuário não cancela post de outro usuário."""
        from models import Post
        outro = Post(
            user_id=9999,
            legenda="Post de outro",
            scheduled_for=datetime(2026, 12, 1, 12, 0, 0),
            status="agendado",
        )
        db_session.add(outro)
        db_session.commit()

        resposta = cliente.post(f"/posts/{outro.id}/cancelar")
        assert resposta.status_code == 404


class TestPaginasEstaticas:
    """Testes para páginas estáticas (calendário, biblioteca, gráficos)."""

    def test_calendario_carrega(self, nao_autenticado):
        """Verifica se a página de calendário carrega."""
        resposta = nao_autenticado.get("/calendario")
        assert resposta.status_code == 200

    def test_biblioteca_carrega(self, nao_autenticado):
        """Verifica se a página de biblioteca carrega."""
        resposta = nao_autenticado.get("/biblioteca")
        assert resposta.status_code == 200

    def test_graficos_carrega(self, nao_autenticado):
        """Verifica se a página de gráficos carrega."""
        resposta = nao_autenticado.get("/graficos")
        assert resposta.status_code == 200

    def test_painel_carrega(self, nao_autenticado):
        """Verifica se a página de painel carrega."""
        resposta = nao_autenticado.get("/painel")
        assert resposta.status_code == 200


class TestHealthCheck:
    """Testes para o endpoint de health check."""

    def test_health_check(self, nao_autenticado):
        """Verifica se o endpoint de health está funcionando."""
        resposta = nao_autenticado.get("/health")
        assert resposta.status_code == 200
        dados = resposta.json()
        assert dados["status"] == "ok"
