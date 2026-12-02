"""
ffmpeg_helper.py — Converte vídeos antes de publicar no Instagram.

O Instagram Reels exige:
- MP4 ou MOV
- Proporção 9:16 (vertical)
- No máximo 90 segundos
- -movflags +faststart
"""

import subprocess
import os


def converter_para_reels(caminho_entrada, caminho_saida):
    """
    Converte um vídeo para o formato exigido pelo Instagram Reels.
    
    Parâmetros:
    - caminho_entrada: arquivo original (qualquer formato)
    - caminho_saida: onde salvar o vídeo convertido
    
    Retorna: True se converteu com sucesso, False se falhar.
    """
    try:
        comando = [
            "ffmpeg",
            "-i", caminho_entrada,
            "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-movflags", "+faststart",
            "-t", "90",
            "-y",
            caminho_saida,
        ]
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if resultado.returncode != 0:
            print(f"Erro do ffmpeg: {resultado.stderr}")
            return False
        return True
    except Exception as e:
        print(f"Erro ao converter vídeo: {e}")
        return False