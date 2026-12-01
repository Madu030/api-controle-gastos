def test_criar_e_listar_categoria(client):
    resp = client.post("/categorias", json={"nome": "Transporte"})
    assert resp.status_code == 201
    assert resp.json()["nome"] == "Transporte"

    lista = client.get("/categorias").json()
    assert [c["nome"] for c in lista] == ["Transporte"]


def test_nao_permite_categoria_duplicada(client, categoria):
    resp = client.post("/categorias", json={"nome": "Alimentação"})
    assert resp.status_code == 409


def test_nao_remove_categoria_com_transacoes(client, categoria):
    client.post(
        "/transacoes",
        json={"descricao": "Mercado", "valor": 50, "tipo": "despesa",
              "data": "2026-11-10", "categoria_id": categoria["id"]},
    )
    assert client.delete(f"/categorias/{categoria['id']}").status_code == 409


def test_remove_categoria_vazia(client, categoria):
    assert client.delete(f"/categorias/{categoria['id']}").status_code == 204
    assert client.get("/categorias").json() == []
