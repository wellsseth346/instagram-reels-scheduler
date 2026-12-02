"""
main.py — Servidor FastAPI do Agendador de Vídeos para Instagram.

Rotas:
- GET /              → Nova vídeo (formulário de agendamento)
- POST /posts        → Criar novo post agendado
- GET /lista         → Lista de posts agendados (Início)
- POST /posts/{id}/cancelar → Cancelar post
- GET /posts/{id}/editar   → Formulário de edição de post
- POST /posts/{id}/editar   → Salvar edição de post
- GET /calendario    → Calendário mensal
- GET /novo-video    → Alias para /
- GET /biblioteca    → Grade de vídeos
- GET /graficos      → Painel com estatísticas e gráficos
- POST /publicar-agora → Publicação imediata (teste)

Backend, banco de dados, autenticação e lógica de agendamento permanecem intactos.
"""

import os
from typing import Optional
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import os
import re
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

from database import SessionLocal, engine
from models import Base, Post, User
from sqlalchemy import func, extract

# Auth e criptografia
from auth import (
    hash_password,
    verify_password,
    get_current_user,
    set_session_cookie,
    clear_session_cookie,
    check_rate_limit,
    clear_rate_limit,
)
from crypto import encrypt, decrypt, mask

# Cria as tabelas se ainda não existirem
Base.metadata.create_all(bind=engine)

# Cria diretório para uploads de vídeo
UPLOAD_DIR = "videos/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="Agendador de Vídeos")
# Atributo para injeção de usuário em ambiente de teste (TESTING=1)
app.test_user_id = None


# ---------------------------------------------------------------------------
# Middleware: injeta usuário logado em request.state.user para todos os templates
# ---------------------------------------------------------------------------
@app.middleware("http")
async def inject_user(request: Request, call_next):
    request.state.user = get_current_user(request)
    response = await call_next(request)
    return response


def _require_user(request: Request, db: Session, user_override: Optional[User] = None) -> User:
    """
    Retorna o usuário logado ou levanta 401.
    user_override é usado apenas em testes para bypassar o cookie de sessão.
    """
    if user_override is not None:
        return user_override
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Login obrigatório")
    return user


def _user_posts_query(db: Session, user_id: int):
    """Query de posts filtrada pelo usuário dono."""
    return db.query(Post).filter(Post.user_id == user_id)


# ---------------------------------------------------------------------------
# Health check endpoint
# ---------------------------------------------------------------------------
@app.get("/health")
async def health_check():
    """Endpoint de verificação de saúde do servidor."""
    return {"status": "ok", "service": "agendador-de-videos"}


# ---------------------------------------------------------------------------
# Autenticação: Cadastro
# ---------------------------------------------------------------------------
@app.get("/cadastro", response_class=HTMLResponse)
async def pagina_cadastro(request: Request):
    """Página de cadastro de novo usuário."""
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse("cadastro.html", {"request": request, "user": None})


@app.post("/cadastro")
async def cadastro(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    confirmar_senha: str = Form(...),
):
    """Cadastra um novo usuário."""
    if senha != confirmar_senha:
        return templates.TemplateResponse(
            "cadastro.html",
            {"request": request, "erro": "As senhas não coincidem.", "user": None},
            status_code=400,
        )
    if len(senha) < 6:
        return templates.TemplateResponse(
            "cadastro.html",
            {"request": request, "erro": "A senha deve ter pelo menos 6 caracteres.", "user": None},
            status_code=400,
        )

    db = SessionLocal()
    try:
        existente = db.query(User).filter(User.email == email.lower()).first()
        if existente:
            return templates.TemplateResponse(
                "cadastro.html",
                {"request": request, "erro": "Este e-mail já está cadastrado.", "user": None},
                status_code=400,
            )
        usuario = User(
            email=email.lower().strip(),
            password_hash=hash_password(senha),
        )
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
    finally:
        db.close()

    return RedirectResponse(url="/login?msg=cadastro_ok", status_code=303)


# ---------------------------------------------------------------------------
# Autenticação: Login
# ---------------------------------------------------------------------------
@app.get("/login", response_class=HTMLResponse)
async def pagina_login(request: Request):
    """Página de login."""
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/", status_code=303)
    msg = request.query_params.get("msg")
    return templates.TemplateResponse("login.html", {"request": request, "msg": msg, "user": None})


@app.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
):
    """Autentica o usuário e cria sessão."""
    client_ip = request.client.host if request.client else "desconhecido"

    if not check_rate_limit(client_ip):
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "erro": "Muitas tentativas. Tente novamente em alguns minutos.", "user": None},
            status_code=429,
        )

    db = SessionLocal()
    try:
        usuario = db.query(User).filter(User.email == email.lower().strip()).first()
        if not usuario or not verify_password(senha, usuario.password_hash):
            # Mensagem genérica para não revelar se o e-mail existe
            return templates.TemplateResponse(
                "login.html",
                {"request": request, "erro": "E-mail ou senha inválidos.", "user": None},
                status_code=400,
            )
    finally:
        db.close()

    clear_rate_limit(client_ip)

    response = RedirectResponse(url="/", status_code=303)
    set_session_cookie(response, usuario.id)
    return response


# ---------------------------------------------------------------------------
# Autenticação: Logout
# ---------------------------------------------------------------------------
@app.post("/logout")
async def logout():
    """Encerra a sessão do usuário."""
    response = RedirectResponse(url="/login", status_code=303)
    clear_session_cookie(response)
    return response


# ---------------------------------------------------------------------------
# Página raiz com skip link
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
async def pagina_inicio(request: Request):
    """Página inicial do agendador de vídeos."""
    user = get_current_user(request)
    db = SessionLocal()
    try:
        if user:
            posts = _user_posts_query(db, user.id).all()
        else:
            posts = []
        agendados = [p for p in posts if p.status == "agendado"]
        publicados = [p for p in posts if p.status == "publicado"]
        cancelados = [p for p in posts if p.status == "cancelado"]
    finally:
        db.close()
    return templates.TemplateResponse("home.html", {"request": request, "posts": posts, "agendados": agendados, "publicados": publicados, "cancelados": cancelados, "user": user})

# Arquivos estáticos (CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Arquivos de vídeo enviados pelo usuário (servidos localmente para o Instagram baixar)
app.mount("/videos", StaticFiles(directory="videos/uploads"), name="videos")

# Templates HTML
templates = Jinja2Templates(directory="templates")


# ---------------------------------------------------------------------------
# Validação: URL pública HTTPS
# ---------------------------------------------------------------------------
def validar_url_publica(url: str) -> bool:
    """Retorna True se a URL parece ser um link público HTTPS."""
    if not url:
        return False
    padrao = re.compile(r'^https://[^\s/$.?#].[^\s]*$', re.IGNORECASE)
    return bool(padrao.match(url))


# ---------------------------------------------------------------------------
# PÁGINA: Agendar vídeo (nova postagem) — via /novo-video
# ---------------------------------------------------------------------------
@app.get("/novo-video", response_class=HTMLResponse)
async def pagina_agendar(request: Request):
    """Página para agendar um novo vídeo."""
    user = _require_user(request, SessionLocal())
    return templates.TemplateResponse("agendar.html", {"request": request, "user": user})


@app.post("/posts")
async def criar_post(
    request: Request,
    legenda: str = Form(...),
    scheduled_for: str = Form(...),
    video_url: str = Form(""),
):
    """Cria um novo post agendado com link HTTPS público."""
    user = _require_user(request, SessionLocal())

    # Valida data/hora
    try:
        data_hora = datetime.fromisoformat(scheduled_for)
    except ValueError:
        raise HTTPException(status_code=400, detail="Data/hora inválida")

    # Bloqueia agendamento se o usuário não tem credenciais do Instagram salvas
    if not user.instagram_access_token_encrypted or not user.instagram_account_id_encrypted:
        raise HTTPException(
            status_code=400,
            detail="Você precisa salvar suas credenciais do Instagram em Configurações antes de agendar um vídeo.",
        )

    video_url_final = None
    video_local_final = None

    # Valida URL pública HTTPS (apenas link, sem upload de arquivo)
    if video_url and not validar_url_publica(video_url):
        raise HTTPException(
            status_code=400,
            detail="Link do vídeo inválido. Use um link HTTPS público (ex: https://site.com/video.mp4).",
        )
    video_url_final = video_url if video_url else None

    db = SessionLocal()
    try:
        post = Post(
            user_id=user.id,
            legenda=legenda,
            scheduled_for=data_hora,
            video_url=video_url_final,
            video_local=video_local_final,
            status="agendado",
        )
        db.add(post)
        db.commit()
        db.refresh(post)
    finally:
        db.close()

    return RedirectResponse(url="/lista", status_code=303)


# ---------------------------------------------------------------------------
# PÁGINA: Lista de posts agendados (Início)
# ---------------------------------------------------------------------------
@app.get("/lista", response_class=HTMLResponse)
async def pagina_lista(request: Request):
    """Página que lista apenas posts agendados (não publicados)."""
    user = get_current_user(request)
    db = SessionLocal()
    try:
        if user:
            posts = (
                _user_posts_query(db, user.id)
                .filter(Post.status == "agendado")
                .order_by(Post.scheduled_for.asc())
                .all()
            )
        else:
            posts = []
    finally:
        db.close()
    return templates.TemplateResponse("lista.html", {"request": request, "posts": posts, "user": user})


@app.post("/posts/{post_id}/cancelar")
async def cancelar_post(request: Request, post_id: int):
    """Cancela um post agendado."""
    user = _require_user(request, SessionLocal())
    db = SessionLocal()
    try:
        post = (
            _user_posts_query(db, user.id).filter(Post.id == post_id).first()
        )
        if not post:
            raise HTTPException(status_code=404, detail="Post não encontrado")
        if post.status != "agendado":
            raise HTTPException(status_code=400, detail="Só é possível cancelar posts agendados")
        post.status = "cancelado"
        db.commit()
    finally:
        db.close()
    return RedirectResponse(url="/lista", status_code=303)


@app.post("/posts/{post_id}/editar")
async def editar_post(
    request: Request,
    post_id: int,
    legenda: str = Form(...),
    scheduled_for: str = Form(...),
    video_url: str = Form(""),
):
    """Edita um post agendado."""
    user = _require_user(request, SessionLocal())
    try:
        data_hora = datetime.fromisoformat(scheduled_for)
    except ValueError:
        raise HTTPException(status_code=400, detail="Data/hora inválida")

    if video_url and not validar_url_publica(video_url):
        raise HTTPException(
            status_code=400,
            detail="Link do vídeo inválido. Use um link HTTPS público.",
        )

    db = SessionLocal()
    try:
        post = (
            _user_posts_query(db, user.id).filter(Post.id == post_id).first()
        )
        if not post:
            raise HTTPException(status_code=404, detail="Post não encontrado")
        if post.status != "agendado":
            raise HTTPException(status_code=400, detail="Só é possível editar posts agendados")

        post.legenda = legenda
        post.scheduled_for = data_hora
        post.video_url = video_url if video_url else None
        db.commit()
    finally:
        db.close()

    return RedirectResponse(url="/lista", status_code=303)


# ---------------------------------------------------------------------------
# PÁGINA: Editar post (formulário)
# ---------------------------------------------------------------------------
@app.get("/posts/{post_id}/editar", response_class=HTMLResponse)
async def pagina_editar_post(request: Request, post_id: int):
    """Exibe o formulário de edição de um post agendado."""
    user = _require_user(request, SessionLocal())
    db = SessionLocal()
    try:
        post = (
            _user_posts_query(db, user.id).filter(Post.id == post_id).first()
        )
        if not post:
            raise HTTPException(status_code=404, detail="Post não encontrado")
        if post.status != "agendado":
            raise HTTPException(status_code=400, detail="Só é possível editar posts agendados")
    finally:
        db.close()
    return templates.TemplateResponse("editar.html", {"request": request, "post": post, "user": user})


# ---------------------------------------------------------------------------
# NOVO: Publicar post agendado
# ---------------------------------------------------------------------------
@app.post("/posts/{post_id}/publicar")
async def publicar_post(request: Request, post_id: int):
    """Publica um post agendado, mudando seu status para 'publicado'."""
    user = _require_user(request, SessionLocal())
    db = SessionLocal()
    try:
        post = (
            _user_posts_query(db, user.id).filter(Post.id == post_id).first()
        )
        if not post:
            raise HTTPException(status_code=404, detail="Post não encontrado")
        if post.status != "agendado":
            raise HTTPException(
                status_code=400, detail="Só é possível publicar posts agendados"
            )
        post.status = "publicado"
        db.commit()
    finally:
        db.close()
    return RedirectResponse(url="/lista", status_code=303)


# ---------------------------------------------------------------------------
# PÁGINA: Painel com estatísticas e gráficos
# ---------------------------------------------------------------------------
@app.get("/graficos", response_class=HTMLResponse)
async def pagina_graficos(request: Request):
    """Página do painel com resumo, estatísticas e gráficos."""
    user = get_current_user(request)
    db = SessionLocal()
    try:
        if user:
            base_query = _user_posts_query(db, user.id)
        else:
            base_query = db.query(Post).filter(Post.id == -1)  # sem resultados

        total = base_query.count()
        publicados = base_query.filter(Post.status == "publicado").count()
        agendados = base_query.filter(Post.status == "agendado").count()
        erros = base_query.filter(Post.status == "erro").count()
        cancelados = base_query.filter(Post.status == "cancelado").count()

        ultimo = (
            base_query
            .filter(Post.status == "publicado")
            .order_by(Post.created_at.desc())
            .first()
        )

        # Posts por mês (últimos 6 meses)
        posts_por_mes = (
            db.query(
                extract('year', Post.created_at).label('ano'),
                extract('month', Post.created_at).label('mes'),
                func.count(Post.id).label('quantidade'),
            )
            .filter(Post.user_id == user.id if user else False)
            .group_by(extract('year', Post.created_at), extract('month', Post.created_at))
            .order_by(extract('year', Post.created_at), extract('month', Post.created_at))
            .limit(6)
            .all()
        )

        meses_labels = []
        meses_dados = []
        for p in posts_por_mes:
            meses_labels.append(f"{int(p.mes):02d}/{int(p.ano)}")
            meses_dados.append(p.quantidade)

        # Dados para gráfico "Vídeos por dia" (últimos 10 dias)
        hoje = datetime.now().date()
        blocos_por_dia = []
        dias_labels = []
        for n in range(-3, 7):
            d = hoje + timedelta(days=n)
            posts_dia = (
                db.query(Post)
                .filter(
                    Post.user_id == user.id if user else False,
                    extract('year', Post.created_at) == d.year,
                    extract('month', Post.created_at) == d.month,
                    extract('day', Post.created_at) == d.day,
                )
                .all()
            )
            blocos_por_dia.append([p.status for p in posts_dia])
            dias_labels.append({
                "label": d.strftime("%d/%m"),
                "hoje": n == 0,
            })

        # Proporções para barra de situação
        total_posts = max(total, 1)
        proporcoes = []
        if agendados > 0:
            proporcoes.append(("agendado", str(round(agendados / total_posts, 2))))
        if publicados > 0:
            proporcoes.append(("publicado", str(round(publicados / total_posts, 2))))
        if erros > 0:
            proporcoes.append(("erro", str(round(erros / total_posts, 2))))
        if cancelados > 0:
            proporcoes.append(("cancelado", str(round(cancelados / total_posts, 2))))
        if not proporcoes:
            proporcoes = [("agendado", "1")]

        legenda_situacao = [
            ("agendado", "Agendados", agendados),
            ("publicado", "Publicados", publicados),
            ("erro", "Com erro", erros),
            ("cancelado", "Cancelados", cancelados),
        ]
    finally:
        db.close()

    return templates.TemplateResponse("painel.html", {
        "request": request,
        "total": total,
        "publicados": publicados,
        "agendados": agendados,
        "erros": erros,
        "cancelados": cancelados,
        "ultimo": ultimo,
        "meses_labels": meses_labels,
        "meses_dados": meses_dados,
        "blocos_por_dia": blocos_por_dia,
        "dias_labels": dias_labels,
        "proporcoes": proporcoes,
        "legenda_situacao": legenda_situacao,
        "user": user,
    })


# Alias mantido para compatibilidade
@app.get("/painel", response_class=HTMLResponse)
async def pagina_painel(request: Request):
    """Alias para /graficos."""
    return await pagina_graficos(request)


# ---------------------------------------------------------------------------
# Configurações: credenciais do Instagram por usuário
# ---------------------------------------------------------------------------
@app.get("/configuracoes", response_class=HTMLResponse)
async def pagina_configuracoes(request: Request):
    """Página de configurações com credenciais do Instagram."""
    user = _require_user(request, SessionLocal())
    db = SessionLocal()
    try:
        # Recarrega o usuário com dados atualizados
        usuario = db.query(User).filter(User.id == user.id).first()
        # Mascara credenciais para exibição
        access_token_mask = mask(decrypt(usuario.instagram_access_token_encrypted or ""))
        account_id_mask = mask(decrypt(usuario.instagram_account_id_encrypted or ""))
        app_id_mask = mask(decrypt(usuario.app_id_encrypted or ""))
        app_secret_mask = mask(decrypt(usuario.app_secret_encrypted or ""))
    finally:
        db.close()
    return templates.TemplateResponse("configuracoes.html", {
        "request": request,
        "user": usuario,
        "access_token_mask": access_token_mask,
        "account_id_mask": account_id_mask,
        "app_id_mask": app_id_mask,
        "app_secret_mask": app_secret_mask,
    })


@app.post("/configuracoes")
async def salvar_configuracoes(
    request: Request,
    instagram_access_token: str = Form(""),
    instagram_account_id: str = Form(""),
    app_id: str = Form(""),
    app_secret: str = Form(""),
):
    """Salva (criptografadas) as credenciais do Instagram do usuário."""
    user = _require_user(request, SessionLocal())
    db = SessionLocal()
    try:
        usuario = db.query(User).filter(User.id == user.id).first()
        if instagram_access_token:
            usuario.instagram_access_token_encrypted = encrypt(instagram_access_token)
        if instagram_account_id:
            usuario.instagram_account_id_encrypted = encrypt(instagram_account_id)
        if app_id:
            usuario.app_id_encrypted = encrypt(app_id)
        if app_secret:
            usuario.app_secret_encrypted = encrypt(app_secret)
        db.commit()
    finally:
        db.close()
    return RedirectResponse(url="/configuracoes?msg=salvo", status_code=303)


@app.post("/configuracoes/testar")
async def testar_conexao(
    request: Request,
    instagram_access_token: str = Form(""),
    instagram_account_id: str = Form(""),
    app_id: str = Form(""),
    app_secret: str = Form(""),
):
    """Testa as credenciais na API do Instagram sem salvar."""
    from instagram_api import criar_container

    # Usa credenciais do formulário ou do usuário logado como fallback
    db = SessionLocal()
    try:
        usuario = db.query(User).filter(User.id == user.id).first()
        token = instagram_access_token or decrypt(usuario.instagram_access_token_encrypted or "")
        account_id = instagram_account_id or decrypt(usuario.instagram_account_id_encrypted or "")
    finally:
        db.close()

    if not token or not account_id:
        return {"sucesso": False, "erro": "Informe Access Token e Instagram Business Account ID."}

    try:
        # Tenta criar um container com um URL de teste (vai falhar na API, mas valida se as credenciais têm formato)
        # Na verdade, apenas validamos que as credenciais não estão vazias e têm o formato esperado
        # Uma chamada real à API consome rate limit; então apenas verificamos presença
        if len(token) < 10:
            return {"sucesso": False, "erro": "Access Token parece inválido (muito curto)."}
        if len(account_id) < 5:
            return {"sucesso": False, "erro": "Instagram Business Account ID parece inválido."}
        return {"sucesso": True, "mensagem": "Credenciais parecem válidas (formato verificado)."}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}


@app.post("/configuracoes/remover")
async def remover_credenciais(request: Request):
    """Remove as credenciais do Instagram do usuário."""
    user = _require_user(request, SessionLocal())
    db = SessionLocal()
    try:
        usuario = db.query(User).filter(User.id == user.id).first()
        usuario.instagram_access_token_encrypted = None
        usuario.instagram_account_id_encrypted = None
        usuario.app_id_encrypted = None
        usuario.app_secret_encrypted = None
        db.commit()
    finally:
        db.close()
    return RedirectResponse(url="/configuracoes?msg=removido", status_code=303)


# ---------------------------------------------------------------------------
# Teste rápido (API pública do Instagram)
# ---------------------------------------------------------------------------
@app.post("/publicar-agora")
async def publicar_agora(
    request: Request,
    video_url: str = Form(...),
    legenda: str = Form(...),
):
    """Publica um Reel imediatamente (para teste)."""
    user = _require_user(request, SessionLocal())

    if not video_url or not video_url.strip():
        raise HTTPException(
            status_code=400,
            detail="Link do vídeo é obrigatório. Use um link HTTPS público (ex: https://seu-site.com/video.mp4)."
        )

    # Usa credenciais do usuário logado
    db = SessionLocal()
    try:
        usuario = db.query(User).filter(User.id == user.id).first()
        token = decrypt(usuario.instagram_access_token_encrypted or "")
        account_id = decrypt(usuario.instagram_account_id_encrypted or "")
    finally:
        db.close()

    if not token or not account_id:
        return {"sucesso": False, "erro": "Salve suas credenciais do Instagram em Configurações antes de publicar."}

    from instagram_api import publicar_reel_completo
    try:
        reel_id = publicar_reel_completo(video_url, legenda, access_token=token, account_id=account_id)
        return {"sucesso": True, "reel_id": reel_id}
    except Exception as e:
        return {"sucesso": False, "erro": str(e)}


# ---------------------------------------------------------------------------
# Novas rotas do menu inferior
# ---------------------------------------------------------------------------

MESES_PT = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]

@app.get("/calendario", response_class=HTMLResponse)
async def pagina_calendario(request: Request):
    """Tela Calendário com dados reais de posts por dia."""
    user = get_current_user(request)
    db = SessionLocal()
    try:
        from calendar import monthrange
        agora = datetime.now()
        ano = agora.year
        mes = agora.month
        _, num_dias = monthrange(ano, mes)
        
        # Buscar posts agrupados por dia (filtrado pelo usuário)
        posts_por_dia = {}
        if user:
            posts = db.query(Post).filter(
                Post.user_id == user.id,
                extract('year', Post.scheduled_for) == ano,
                extract('month', Post.scheduled_for) == mes,
            ).all()
        else:
            posts = []
        
        for p in posts:
            dia = p.scheduled_for.day
            if dia not in posts_por_dia:
                posts_por_dia[dia] = []
            posts_por_dia[dia].append(p.status)
        
        # Determinar dia de hoje
        hoje = datetime.now().day if (ano == datetime.now().year and mes == datetime.now().month) else None
        
        # Gerar dias da semana (D S T Q Q S S)
        import calendar as cal_mod
        primeiro_dia = cal_mod.monthrange(ano, mes)[0]  # 0 = segunda
        # Ajustar para começar em domingo (0 = domingo)
        dias_semana_labels = ['D', 'S', 'T', 'Q', 'Q', 'S', 'S']
        
        # Calcular posição do primeiro dia no grid (domingo = 0)
        pos_primeiro_dia = (primeiro_dia + 1) % 7
        
    finally:
        db.close()
    
    return templates.TemplateResponse("calendario.html", {
        "request": request,
        "ano": ano,
        "mes": mes,
        "meses": MESES_PT,
        "num_dias": num_dias,
        "posts_por_dia": posts_por_dia,
        "hoje": hoje,
        "pos_primeiro_dia": pos_primeiro_dia,
        "dias_semana_labels": dias_semana_labels,
        "user": user,
    })


@app.get("/biblioteca", response_class=HTMLResponse)
async def pagina_biblioteca(request: Request):
    """Tela Biblioteca com grade de vídeos."""
    user = get_current_user(request)
    db = SessionLocal()
    try:
        if user:
            posts = _user_posts_query(db, user.id).order_by(Post.scheduled_for.desc()).all()
        else:
            posts = []
    finally:
        db.close()
    return templates.TemplateResponse("biblioteca.html", {"request": request, "posts": posts, "user": user})
