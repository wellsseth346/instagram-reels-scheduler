FROM python:3.11-slim

# Instala ffmpeg (obrigatório para converter vídeos para o formato Reels)
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código da aplicação
COPY . .

# Entry point que sobe scheduler + servidor web
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

# Porta do Render
ENV PORT=8000

ENTRYPOINT ["./entrypoint.sh"]
