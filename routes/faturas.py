from datetime import date

from flask import Blueprint, render_template, redirect, url_for, flash, abort

from database.db import consultar, executar

faturas_route = Blueprint('faturas', __name__)


# histórico de transações
@faturas_route.route('/faturas')
def listar():
    faturas = consultar("""
        SELECT f.*, c.nome AS cliente FROM faturas f
        JOIN encomendas e ON e.id = f.encomenda_id
        JOIN clientes c ON c.id = e.cliente_id
        ORDER BY f.id DESC
    """)
    total_faturado = sum(f['valor'] for f in faturas)
    total_recebido = sum(f['valor'] for f in faturas if f['data_pagamento'])
    return render_template('faturas.html', faturas=faturas, total_faturado=total_faturado, total_recebido=total_recebido)


@faturas_route.route('/faturas/<int:id>')
def ver(id):
    fatura = consultar("""
        SELECT f.*, c.nome, c.empresa, c.nif, c.email FROM faturas f
        JOIN encomendas e ON e.id = f.encomenda_id
        JOIN clientes c ON c.id = e.cliente_id
        WHERE f.id = %s
    """, (id,))
    if not fatura:
        abort(404)

    itens = consultar("""
        SELECT i.*, t.cor, t.qualidade FROM itens_encomenda i
        JOIN tipos_vidro t ON t.id = i.tipos_vidro_id
        WHERE i.encomenda_id = %s
    """, (fatura[0]['encomenda_id'],))
    return render_template('fatura.html', fatura=fatura[0], itens=itens)


@faturas_route.route('/faturas/<int:id>/pagar', methods=['POST'])
def pagar(id):
    executar("UPDATE faturas SET data_pagamento = %s WHERE id = %s", (date.today(), id))
    flash('Pagamento registado')
    return redirect(url_for('faturas.ver', id=id))
