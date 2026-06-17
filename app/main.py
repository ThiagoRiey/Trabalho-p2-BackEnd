from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers import usuario, estacao, jogo, sessao_lan, transacao_jogo 
from app.core.exceptions import DomainException

# Esta é a variável "app" que o Uvicorn estava procurando e não achou
app = FastAPI(
    title="API de Gestão LAN House & Jogos",
    description="API RESTful para o trabalho da faculdade",
    version="1.0.0"
)

# <-- 2. Handler Global de Exceções -->
@app.exception_handler(DomainException)
async def domain_exception_handler(request: Request, exc: DomainException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "message": exc.message,
            "details": exc.details
        }
    )

# <-- 2. Ligamos o router de utilizadores à API principal aqui!
app.include_router(usuario.router)
app.include_router(transacao_jogo.router)
app.include_router(estacao.router)
app.include_router(jogo.router)
app.include_router(sessao_lan.router)


# Endpoint de teste de saúde (Health Check)
@app.get("/", tags=["Health"])
def root():
    return JSONResponse(
        content={"status": "online", "message": "API rodando perfeitamente dentro do Docker!"}
    )

