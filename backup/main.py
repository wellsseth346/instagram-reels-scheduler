"""
main.py — Servidor FastAPI.

Telas e rotas:
- GET /          : página principal (formulário + lista de posts)
- POST /posts    : cria um novo post agendado
- GET /posts     : lista todos os posts (JSON)
- POST /posts/{id}/cancelar : cancela um post
- POST /posts/{id}/editar   : edita legenda e data/hora
"""

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime
import os

from database import SessionLocal, engine
from models import Base, Post

# Cria as tabelas
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Instagram Reels Scheduler")

# Arquivos estáticos (CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates HTML
templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
async def pagina_principal(request: Request):
    """Mostra a página com formulário e lista de posts."""
    db = SessionLocal()
    posts = db.query(Post).order_by(Post.scheduled_for.desc()).all()
    db.close()
    return templates.TemplateResponse("index.html", {"request": request, "posts": posts})


@app.post("/posts")
async def criar_post(
    legenda: str = Form(...),
    scheduled_for: str = Form(...),
    video_url: str = Form(""),
):
    """
    Cria um novo post agendado.
    scheduled_for vem no formato "YYYY-MM-DDTHH:MM" (do input datetime-local do HTML).
    """
    # Converte a string de data/hora para objeto datetime
    try:
        data_hora = datetime.fromisoformat(scheduled_for)
    except ValueError:
        raise HTTPException(status_code=400, detail="Data/hora inválida")

    db = SessionLocal()
    post = Post(
        legenda=legenda,
        scheduled_for=data_hora,
        video_url=video_url if video_url else None,
        video_local=None,
        status="agendado",
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    db.close()

    return RedirectResponse(url="/", status_code=303)


@app.get("/posts")
def listar_posts():
    """Retorna todos os posts em JSON (para o JavaScript usar se quiser)."""
    db = SessionLocal()
    posts = db.query(Post).order_by(Post.scheduled_for.desc()).all()
    resultado = []
    for p in posts:
        resultado.append({
            "id": p.id,
            "legenda": p.legenda,
            "scheduled_for": p.scheduled_for.isoformat() if p.scheduled_for else None,
            "status": p.status,
            "error_message": p.error_message,
            "video_url": p.video_url,
        })
    db.close()
    return resultado


@app.post("/posts/{post_id}/cancelar")
async def cancelar_post(post_id: int):
    """Cancela um post agendado (mudando status para 'cancelado')."""
    db = SessionLocal()
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        db.close()
        raise HTTPException(status_code=404, detail="Post não encontrado")
    if post.status != "agendado":
        db.close()
        raise HTTPException(status_code=400, detail="Só é possível cancelar posts agendados")
    post.status = "cancelado"
    db.commit()
    db.close()
    return RedirectResponse(url="/", status_code=303)


@app.post("/posts/{post_id}/editar")
async def editar_post(
    post_id: int,
    legenda: str = Form(...),
    scheduled_for: str = Form(...),
    video_url: str = Form(""),
):
    """Edita um post agendado."""
    try:
        data_hora = datetime.fromisoformat(scheduled_for)
    except ValueError:
        raise HTTPException(status_code=400, detail="Data/hora inválida")

    db = SessionLocal()
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        db.close()
        raise HTTPException(status_code=404, detail="Post não encontrado")
    if post.status != "agendado":
        db.close()
        raise HTTPException(status_code=400, detail="Só é possível editar posts agendados")

    post.legenda = legenda
    post.scheduled_for = data_hora
    post.video_url = video_url if video_url else None
    db.commit()
    db.close()

    return RedirectResponse(url="/", status_code=303)


@app.post("/publicar-agora")
async def publicar_agora(video_url: str = Form(...), legenda: str = Form(...)):
    """Publica um Reel imediatamente (para teste)."""
    from instagram_api import publicar_reel_completo
    try:
        reel_id = publicar_reel_completo(video_url, legenda)
        return {"sucesso": True, "reel_id": reel_id}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}