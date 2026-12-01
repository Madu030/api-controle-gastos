from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import extract, func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Categoria, TipoTransacao, Transacao
from app.schemas import Resumo, TotalCategoria, TransacaoCreate, TransacaoOut, TransacaoUpdate

router = APIRouter(prefix="/transacoes", tags=["Transações"])

MES_REGEX = r"^\d{4}-(0[1-9]|1[0-2])$"


def _buscar_ou_404(db: Session, transacao_id: int) -> Transacao:
    transacao = db.get(Transacao, transacao_id)
    if not transacao:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Transação não encontrada")
    return transacao


def _validar_categoria(db: Session, categoria_id: int) -> None:
    if not db.get(Categoria, categoria_id):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Categoria inexistente")


@router.post("", response_model=TransacaoOut, status_code=status.HTTP_201_CREATED)
def criar_transacao(dados: TransacaoCreate, db: Session = Depends(get_db)):
    _validar_categoria(db, dados.categoria_id)
    transacao = Transacao(**dados.model_dump())
    db.add(transacao)
    db.commit()
    db.refresh(transacao)
    return transacao


@router.get("", response_model=list[TransacaoOut])
def listar_transacoes(
    mes: str | None = Query(default=None, pattern=MES_REGEX, examples=["2026-11"]),
    tipo: TipoTransacao | None = None,
    categoria_id: int | None = None,
    db: Session = Depends(get_db),
):
    consulta = select(Transacao)
    if mes:
        ano, m = map(int, mes.split("-"))
        consulta = consulta.where(
            extract("year", Transacao.data) == ano, extract("month", Transacao.data) == m
        )
    if tipo:
        consulta = consulta.where(Transacao.tipo == tipo)
    if categoria_id:
        consulta = consulta.where(Transacao.categoria_id == categoria_id)
    return db.scalars(consulta.order_by(Transacao.data.desc(), Transacao.id.desc())).all()


# Fica antes de /{transacao_id} para "resumo" não ser lido como um id
@router.get("/resumo", response_model=Resumo)
def resumo_mensal(
    mes: str = Query(default_factory=lambda: date.today().strftime("%Y-%m"), pattern=MES_REGEX),
    db: Session = Depends(get_db),
):
    ano, m = map(int, mes.split("-"))
    linhas = db.execute(
        select(Categoria.nome, Transacao.tipo, func.sum(Transacao.valor))
        .join(Transacao.categoria)
        .where(extract("year", Transacao.data) == ano, extract("month", Transacao.data) == m)
        .group_by(Categoria.nome, Transacao.tipo)
        .order_by(func.sum(Transacao.valor).desc())
    ).all()

    por_categoria = [
        TotalCategoria(categoria=nome, tipo=tipo, total=Decimal(total).quantize(Decimal("0.01")))
        for nome, tipo, total in linhas
    ]
    receitas = sum((c.total for c in por_categoria if c.tipo == TipoTransacao.RECEITA), Decimal("0.00"))
    despesas = sum((c.total for c in por_categoria if c.tipo == TipoTransacao.DESPESA), Decimal("0.00"))

    return Resumo(
        mes=mes,
        total_receitas=receitas,
        total_despesas=despesas,
        saldo=receitas - despesas,
        por_categoria=por_categoria,
    )


@router.get("/{transacao_id}", response_model=TransacaoOut)
def obter_transacao(transacao_id: int, db: Session = Depends(get_db)):
    return _buscar_ou_404(db, transacao_id)


@router.patch("/{transacao_id}", response_model=TransacaoOut)
def atualizar_transacao(transacao_id: int, dados: TransacaoUpdate, db: Session = Depends(get_db)):
    transacao = _buscar_ou_404(db, transacao_id)
    alteracoes = dados.model_dump(exclude_unset=True)
    if "categoria_id" in alteracoes:
        _validar_categoria(db, alteracoes["categoria_id"])
    for campo, valor in alteracoes.items():
        setattr(transacao, campo, valor)
    db.commit()
    db.refresh(transacao)
    return transacao


@router.delete("/{transacao_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_transacao(transacao_id: int, db: Session = Depends(get_db)):
    db.delete(_buscar_ou_404(db, transacao_id))
    db.commit()
