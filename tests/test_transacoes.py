def nova_transacao(client, categoria_id, **extra):
    dados = {"descricao": "Mercado", "valor": "150.90", "tipo": "despesa",
             "data": "2026-11-10", "categoria_id": categoria_id}
    dados.update(extra)
    return client.post("/transacoes", json=dados)


def test_criar_transacao(client, categoria):
    resp = nova_transacao(client, categoria["id"])
    assert resp.status_code == 201
    corpo = resp.json()
    assert corpo["descricao"] == "Mercado"
    assert corpo["valor"] == "150.90"


def test_rejeita_valor_negativo(client, categoria):
    assert nova_transacao(client, categoria["id"], valor=-10).status_code == 422


def test_rejeita_categoria_inexistente(client):
    assert nova_transacao(client, 999).status_code == 422


def test_obter_transacao_inexistente(client):
    assert client.get("/transacoes/999").status_code == 404


def test_filtrar_por_mes(client, categoria):
    nova_transacao(client, categoria["id"], data="2026-10-05")
    nova_transacao(client, categoria["id"], data="2026-11-05")
    resp = client.get("/transacoes", params={"mes": "2026-11"})
    assert len(resp.json()) == 1


def test_mes_invalido(client):
    assert client.get("/transacoes", params={"mes": "2026-13"}).status_code == 422


def test_atualizar_e_remover(client, categoria):
    t = nova_transacao(client, categoria["id"]).json()

    resp = client.patch(f"/transacoes/{t['id']}", json={"valor": "200.00"})
    assert resp.status_code == 200
    assert resp.json()["valor"] == "200.00"
    assert resp.json()["descricao"] == "Mercado"  # campos não enviados continuam iguais

    assert client.delete(f"/transacoes/{t['id']}").status_code == 204
    assert client.get(f"/transacoes/{t['id']}").status_code == 404


def test_resumo_mensal(client, categoria):
    salario = client.post("/categorias", json={"nome": "Salário"}).json()
    nova_transacao(client, salario["id"], descricao="Salário", valor="3000.00", tipo="receita")
    nova_transacao(client, categoria["id"], valor="150.90")
    nova_transacao(client, categoria["id"], valor="49.10")
    nova_transacao(client, categoria["id"], valor="999", data="2026-10-01")  # outro mês

    resumo = client.get("/transacoes/resumo", params={"mes": "2026-11"}).json()
    assert resumo["total_receitas"] == "3000.00"
    assert resumo["total_despesas"] == "200.00"
    assert resumo["saldo"] == "2800.00"
    assert {"categoria": "Alimentação", "tipo": "despesa", "total": "200.00"} in resumo["por_categoria"]
