"""
test_instagram_api.py — Testes da integração com Instagram Graph API.

Usa mocks para simular respostas da API do Instagram sem depender de rede real.
"""

from unittest.mock import MagicMock, patch

import pytest


class TestCriacaoContainer:
    """Testes para criação de container de mídia no Instagram."""

    @patch("instagram_api.requests.post")
    def test_criar_container_sucesso(self, mock_post):
        """Verifica criação de container com resposta bem-sucedida."""
        from instagram_api import criar_container

        mock_resposta = MagicMock()
        mock_resposta.status_code = 200
        mock_resposta.json.return_value = {"id": "container_123"}
        mock_post.return_value = mock_resposta

        container_id = criar_container("https://exemplo.com/video.mp4", "Legenda teste")
        assert container_id == "container_123"
        mock_post.assert_called_once()

    @patch("instagram_api.requests.post")
    def test_criar_container_erro(self, mock_post):
        """Verifica erro na criação de container."""
        from instagram_api import criar_container

        mock_resposta = MagicMock()
        mock_resposta.status_code = 400
        mock_resposta.text = "Token inválido"
        mock_post.return_value = mock_resposta

        with pytest.raises(Exception) as exc:
            criar_container("https://exemplo.com/video.mp4", "Legenda")
        assert "Erro ao criar container" in str(exc.value)


class TestConsultaStatus:
    """Testes para consulta de status do container."""

    @patch("instagram_api.requests.get")
    def test_consulta_status_finished(self, mock_get):
        """Verifica consulta quando vídeo está pronto."""
        from instagram_api import consultar_status

        mock_resposta = MagicMock()
        mock_resposta.status_code = 200
        mock_resposta.json.return_value = {"status_code": "FINISHED"}
        mock_get.return_value = mock_resposta

        resultado = consultar_status("container_123")
        assert resultado is True

    @patch("instagram_api.requests.get")
    def test_consulta_status_erro(self, mock_get):
        """Verifica erro quando Instagram rejeita vídeo."""
        from instagram_api import consultar_status

        mock_resposta = MagicMock()
        mock_resposta.status_code = 200
        mock_resposta.json.return_value = {"status_code": "ERROR"}
        mock_get.return_value = mock_resposta

        with pytest.raises(Exception) as exc:
            consultar_status("container_123")
        assert "rejeitou o vídeo" in str(exc.value)

    @patch("instagram_api.requests.get")
    def test_consulta_status_em_progresso(self, mock_get):
        """Verifica consulta quando vídeo ainda está processando."""
        from instagram_api import consultar_status

        mock_resposta_em_progresso = MagicMock()
        mock_resposta_em_progresso.status_code = 200
        mock_resposta_em_progresso.json.return_value = {"status_code": "IN_PROGRESS"}

        mock_resposta_pronto = MagicMock()
        mock_resposta_pronto.status_code = 200
        mock_resposta_pronto.json.return_value = {"status_code": "FINISHED"}

        mock_get.side_effect = [mock_resposta_em_progresso, mock_resposta_pronto]

        resultado = consultar_status("container_123", max_tentativas=2)
        assert resultado is True


class TestPublicacaoReel:
    """Testes para publicação do Reel."""

    @patch("instagram_api.requests.post")
    def test_publicar_reel_sucesso(self, mock_post):
        """Verifica publicação bem-sucedida."""
        from instagram_api import publicar_reel

        mock_resposta = MagicMock()
        mock_resposta.status_code = 200
        mock_resposta.json.return_value = {"id": "reel_123"}
        mock_post.return_value = mock_resposta

        reel_id = publicar_reel("container_123")
        assert reel_id == "reel_123"

    @patch("instagram_api.requests.post")
    def test_publicar_reel_erro(self, mock_post):
        """Verifica erro na publicação."""
        from instagram_api import publicar_reel

        mock_resposta = MagicMock()
        mock_resposta.status_code = 400
        mock_resposta.text = "Limite excedido"
        mock_post.return_value = mock_resposta

        with pytest.raises(Exception) as exc:
            publicar_reel("container_123")
        assert "Erro ao publicar" in str(exc.value)


class TestPublicacaoCompleta:
    """Testes para publicação completa (criar container + aguardar + publicar)."""

    @patch("instagram_api.criar_container")
    @patch("instagram_api.consultar_status")
    @patch("instagram_api.publicar_reel")
    def test_publicacao_completa_sucesso(
        self, mock_publicar, mock_consultar, mock_criar
    ):
        """Verifica fluxo completo de publicação."""
        from instagram_api import publicar_reel_completo

        mock_criar.return_value = "container_123"
        mock_consultar.return_value = True
        mock_publicar.return_value = "reel_456"

        reel_id = publicar_reel_completo(
            "https://exemplo.com/video.mp4", "Legenda teste"
        )
        assert reel_id == "reel_456"
        mock_criar.assert_called_once_with(
            "https://exemplo.com/video.mp4", "Legenda teste", None, None
        )
        mock_consultar.assert_called_once_with("container_123", None)
        mock_publicar.assert_called_once_with("container_123", None, None)