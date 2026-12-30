from datetime import date, datetime

from extensions import db as _db
from horario import limites_do_dia, para_horario_local
from models import Movimentacao, Produto
from tests.conftest import cria_admin, cria_empresa, login


def _cria_produto(empresa):
    produto = Produto(
        nome="Caneta", codigo="C1", empresa_id=empresa.id,
        quantidade_atual=100, preco_custo=4, preco_venda=10,
    )
    _db.session.add(produto)
    _db.session.commit()
    return produto


def test_receita_e_lucro_somam_mais_de_20_vendas(client, app):
    empresa = cria_empresa()
    cria_admin(empresa)
    produto = _cria_produto(empresa)
    for _ in range(25):
        _db.session.add(Movimentacao(
            produto_id=produto.id, tipo="saida", quantidade=1, preco_unitario=10,
        ))
    _db.session.commit()
    login(client)

    html = client.get("/").get_data(as_text=True)

    # 25 vendas de R$ 10, com custo de R$ 4 cada
    assert "R$ 250,00" in html
    assert "R$ 150,00" in html


def test_dia_comeca_a_meia_noite_de_brasilia():
    inicio, fim = limites_do_dia(date(2026, 12, 29))

    # Brasília está 3 horas atrás do UTC, que é como o banco guarda as datas.
    assert inicio == datetime(2026, 12, 29, 3, 0)
    assert fim == datetime(2026, 12, 30, 3, 0)


def test_historico_usa_o_dia_de_brasilia(client, app):
    empresa = cria_empresa()
    cria_admin(empresa)
    produto = _cria_produto(empresa)
    # 22h do dia 28 em Brasília já é dia 29 em UTC
    _db.session.add(Movimentacao(
        produto_id=produto.id, tipo="saida", quantidade=1,
        observacao="venda-da-noite", criado_em=datetime(2026, 12, 29, 1, 0),
    ))
    _db.session.commit()
    login(client)

    dia_28 = client.get("/movimentacoes/historico?data=2026-12-28").get_data(as_text=True)
    dia_29 = client.get("/movimentacoes/historico?data=2026-12-29").get_data(as_text=True)

    assert "28/12/2026 22:00" in dia_28
    assert "28/12/2026 22:00" not in dia_29


def test_horario_vazio_nao_quebra():
    assert para_horario_local(None) is None
