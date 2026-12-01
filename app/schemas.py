from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models import TipoTransacao


# ---------- Categoria ----------
class CategoriaCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=50, examples=["Alimentação"])


class CategoriaOut(CategoriaCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Transação ----------
class TransacaoBase(BaseModel):
    descricao: str = Field(min_length=1, max_length=120, examples=["Mercado"])
    valor: Decimal = Field(gt=0, max_digits=12, decimal_places=2, examples=[150.90])
    tipo: TipoTransacao
    data: date
    categoria_id: int


class TransacaoCreate(TransacaoBase):
    pass


class TransacaoUpdate(BaseModel):
    """Todos os campos opcionais: atualiza só o que for enviado."""
    descricao: str | None = Field(default=None, min_length=1, max_length=120)
    valor: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    tipo: TipoTransacao | None = None
    data: date | None = None
    categoria_id: int | None = None


class TransacaoOut(TransacaoBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


# ---------- Resumo ----------
class TotalCategoria(BaseModel):
    categoria: str
    tipo: TipoTransacao
    total: Decimal


class Resumo(BaseModel):
    mes: str
    total_receitas: Decimal
    total_despesas: Decimal
    saldo: Decimal
    por_categoria: list[TotalCategoria]
