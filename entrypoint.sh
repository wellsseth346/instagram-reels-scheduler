#!/bin/bash
set -e

# Inicia o agendador em segundo plano (roda a cada minuto)
python scheduler.py &

# Pequena pausa para o scheduler iniciar
sleep 2

# Inicia o servidor FastAPI em primeiro plano (mantém o container vivo)
exec python -m uvicorn main:app --host 0.0.0.0 --port "${PORT:-8000}"
