# 💰 API de Controle de Gastos

![CI](https://github.com/Madu030/api-controle-gastos/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)

API REST para registrar **receitas e despesas**, organizar por **categorias** e ver o **resumo do mês** (total de receitas, despesas, saldo e gastos por categoria).

## 🛠️ Tecnologias

- **Python 3.12** + **FastAPI**
- **SQLAlchemy 2.0** (ORM)
- **PostgreSQL** (com Docker) ou **SQLite** (local)
- **Pydantic** para validação dos dados
- **Pytest** para os testes
- **Docker / Docker Compose**
- **GitHub Actions** rodando os testes a cada push

## 📁 Estrutura

```
app/
├── main.py            # cria a aplicação e registra as rotas
├── database.py        # conexão com o banco
├── models.py          # tabelas (Categoria, Transacao)
├── schemas.py         # formatos de entrada e saída (Pydantic)
└── routers/
    ├── categorias.py
    └── transacoes.py
tests/                 # testes com banco em memória
```

## 🚀 Como rodar

### Com Docker (recomendado)

```bash
cp .env.example .env      # ajuste as senhas
docker compose up --build
```

### Sem Docker

```bash
python -m venv .venv
source .venv/bin/activate      # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Sem a variável `DATABASE_URL`, a API usa um arquivo SQLite (`gastos.db`).

Acesse a documentação interativa em **http://localhost:8000/docs**.

## 📌 Endpoints

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/categorias` | Cria uma categoria |
| `GET` | `/categorias` | Lista as categorias |
| `DELETE` | `/categorias/{id}` | Remove uma categoria (só se não tiver transações) |
| `POST` | `/transacoes` | Cria uma receita ou despesa |
| `GET` | `/transacoes?mes=2026-11&tipo=despesa&categoria_id=1` | Lista com filtros opcionais |
| `GET` | `/transacoes/{id}` | Busca uma transação |
| `PATCH` | `/transacoes/{id}` | Atualiza só os campos enviados |
| `DELETE` | `/transacoes/{id}` | Remove uma transação |
| `GET` | `/transacoes/resumo?mes=2026-11` | Resumo do mês |
| `GET` | `/health` | Verifica se a API está no ar |

## 💡 Exemplos

**Criar uma despesa**

```bash
curl -X POST http://localhost:8000/transacoes \
  -H "Content-Type: application/json" \
  -d '{"descricao": "Compra do mês", "valor": "420.50", "tipo": "despesa", "data": "2026-11-08", "categoria_id": 2}'
```

**Resumo do mês**

```bash
curl "http://localhost:8000/transacoes/resumo?mes=2026-11"
```

```json
{
  "mes": "2026-11",
  "total_receitas": "3000.00",
  "total_despesas": "420.50",
  "saldo": "2579.50",
  "por_categoria": [
    {"categoria": "Salário", "tipo": "receita", "total": "3000.00"},
    {"categoria": "Mercado", "tipo": "despesa", "total": "420.50"}
  ]
}
```

## ✅ Regras de negócio

- O valor precisa ser maior que zero (o `tipo` diz se é receita ou despesa).
- Não é possível criar duas categorias com o mesmo nome.
- Uma categoria com transações não pode ser removida.
- Os valores usam `Decimal`, sem erros de arredondamento de `float`.

## 🧪 Testes

```bash
pytest -v
```

## 🗺️ Próximos passos

- [ ] Migrations com Alembic
- [ ] Autenticação com JWT (cada usuário vê só os seus gastos)
- [ ] Paginação na listagem
- [ ] Exportar transações em CSV
- [ ] Deploy no Render

---

Feito por [Madu030](https://github.com/Madu030)
