from flask import Blueprint, render_template
from flask_login import login_required, current_user
from extensions import db
from models import Produto, Movimentacao
from horario import hoje, limites_do_dia

bp = Blueprint('dashboard', __name__)


@bp.route('/')
@login_required
def index():
    produtos = Produto.query.filter_by(empresa_id=current_user.empresa_id).all()
    criticos = [p for p in produtos if p.estoque_critico]

    inicio_hoje, fim_hoje = limites_do_dia(hoje())

    # Todas as movimentações do dia entram nos totais. A tela lista só as 20 últimas.
    movs_do_dia = (
        Movimentacao.query
        .join(Produto)
        .filter(
            Produto.empresa_id == current_user.empresa_id,
            Movimentacao.criado_em >= inicio_hoje,
            Movimentacao.criado_em < fim_hoje,
        )
        .order_by(Movimentacao.criado_em.desc())
        .all()
    )

    receita_hoje = sum(
        float(m.preco_unitario) * m.quantidade
        for m in movs_do_dia
        if m.tipo == 'saida' and m.preco_unitario is not None
    )
    custo_hoje = sum(
        float(m.preco_unitario) * m.quantidade
        for m in movs_do_dia
        if m.tipo == 'entrada' and m.preco_unitario is not None
    )
    lucro_hoje = 0.0
    for m in movs_do_dia:
        if m.tipo == 'saida' and m.preco_unitario is not None:
            custo_unit = float(m.produto.preco_custo) if m.produto.preco_custo else 0.0
            lucro_hoje += (float(m.preco_unitario) - custo_unit) * m.quantidade

    return render_template(
        'dashboard/index.html',
        total_produtos=len(produtos),
        total_criticos=len(criticos),
        produtos_criticos=criticos,
        movs_hoje=movs_do_dia[:20],
        entradas_hoje=sum(1 for m in movs_do_dia if m.tipo == 'entrada'),
        saidas_hoje=sum(1 for m in movs_do_dia if m.tipo == 'saida'),
        receita_hoje=receita_hoje,
        lucro_hoje=lucro_hoje,
    )
