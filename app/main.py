from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import categorias, transacoes


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Cria as tabelas ao iniciar (num próximo passo dá para trocar por migrations com Alembic)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="API de Controle de Gastos",
    description="Registre receitas e despesas e veja o resumo do mês por categoria.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(categorias.router)
app.include_router(transacoes.router)


@app.get("/health", tags=["Status"])
def health():
    return {"status": "ok"}
