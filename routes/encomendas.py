from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort

from database.db import consultar, executar

encomendas_route = Blueprint('encomendas', __name__)


def buscar_encomenda(id):
    encomenda = consultar("""
        SELECT e.*, c.nome AS cliente FROM encomendas e
        JOIN clientes c ON c.id = e.cliente_id
        WHERE e.id = %s
    """, (id,))
    if not encomenda:
        abort(404)
    return encomenda[0]


def atualizar_total(id):
    # o total da encomenda é a soma das linhas
    executar("""UPDATE encomendas SET valor_total =
                (SELECT COALESCE(SUM(total_linha), 0) FROM itens_encomenda WHERE encomenda_id = %s)
                WHERE id = %s""", (id, id))


def mudar_estado_lotes(id, estado):
    # muda o estado de todos os lotes desta encomenda
    executar("""UPDATE lotes_vidro SET estado = %s
                WHERE id IN (SELECT lote_id FROM itens_encomenda WHERE encomenda_id = %s)""", (estado, id))


def voltar(id):
    return redirect(url_for('encomendas.ver', id=id))


@encomendas_route.route('/encomendas')
def listar():
    encomendas = consultar("""
        SELECT e.*, c.nome AS cliente FROM encomendas e
        JOIN clientes c ON c.id = e.cliente_id
        ORDER BY e.id DESC
    """)
    clientes = consultar("SELECT id, nome FROM clientes ORDER BY nome")
    return render_template('encomendas.html', encomendas=encomendas, clientes=clientes, hoje=date.today())


@encomendas_route.route('/encomendas/nova', methods=['POST'])
def nova():
    novo_id = executar("INSERT INTO encomendas (cliente_id, data_ecomenda) VALUES (%s, %s)",
                       (request.form['cliente'], request.form['data']))
    flash('Encomenda criada. Agora adiciona os itens.')
    return voltar(novo_id)


@encomendas_route.route('/encomendas/<int:id>')
def ver(id):
    encomenda = buscar_encomenda(id)
    itens = consultar("""
        SELECT i.*, t.cor, t.qualidade FROM itens_encomenda i
        JOIN tipos_vidro t ON t.id = i.tipos_vidro_id
        WHERE i.encomenda_id = %s
    """, (id,))
    lotes = consultar("""
        SELECT l.id, l.peso_kg, t.cor, t.qualidade FROM lotes_vidro l
        JOIN tipos_vidro t ON t.id = l.tipos_vidro_id
        WHERE l.estado = 'disponivel'
    """)
    fatura = consultar("SELECT id FROM faturas WHERE encomenda_id = %s", (id,))
    return render_template('encomenda.html', encomenda=encomenda, itens=itens, lotes=lotes, fatura=fatura)


@encomendas_route.route('/encomendas/<int:id>/item', methods=['POST'])
def adicionar_item(id):
    encomenda = buscar_encomenda(id)
    lote = consultar("SELECT * FROM lotes_vidro WHERE id = %s AND estado = 'disponivel'", (request.form['lote'],))
    peso = float(request.form['peso'])
    preco = float(request.form['preco'])

    if encomenda['estado'] != 'pendente':
        flash('Só se podem alterar encomendas pendentes')
    elif not lote:
        flash('Esse lote não está disponível')
    elif peso <= 0 or preco < 0:
        flash('O peso tem de ser maior que 0 e o preço não pode ser negativo')
    elif peso > lote[0]['peso_kg']:
        flash(f"O lote só tem {lote[0]['peso_kg']} kg")
    else:
        lote = lote[0]
        executar("""INSERT INTO itens_encomenda (encomenda_id, lote_id, tipos_vidro_id, peso, preco_unitario, total_linha)
                    VALUES (%s, %s, %s, %s, %s, %s)""",
                 (id, lote['id'], lote['tipos_vidro_id'], peso, preco, round(peso * preco, 2)))
        executar("UPDATE lotes_vidro SET estado = 'reservado' WHERE id = %s", (lote['id'],))
        atualizar_total(id)
        flash('Item adicionado')

    return voltar(id)


@encomendas_route.route('/encomendas/<int:id>/item/<int:item_id>/remover', methods=['POST'])
def remover_item(id, item_id):
    encomenda = buscar_encomenda(id)
    item = consultar("SELECT lote_id FROM itens_encomenda WHERE id = %s", (item_id,))

    if encomenda['estado'] != 'pendente' or not item:
        flash('Só se podem alterar encomendas pendentes')
    else:
        executar("DELETE FROM itens_encomenda WHERE id = %s", (item_id,))
        executar("UPDATE lotes_vidro SET estado = 'disponivel' WHERE id = %s", (item[0]['lote_id'],))
        atualizar_total(id)
        flash('Item removido')

    return voltar(id)


@encomendas_route.route('/encomendas/<int:id>/confirmar', methods=['POST'])
def confirmar(id):
    encomenda = buscar_encomenda(id)
    itens = consultar("SELECT id FROM itens_encomenda WHERE encomenda_id = %s", (id,))

    if encomenda['estado'] != 'pendente' or not itens:
        flash('Só se podem confirmar encomendas pendentes e com itens')
    else:
        executar("UPDATE encomendas SET estado = 'confirmada' WHERE id = %s", (id,))
        flash('Encomenda confirmada')

    return voltar(id)


@encomendas_route.route('/encomendas/<int:id>/cancelar', methods=['POST'])
def cancelar(id):
    encomenda = buscar_encomenda(id)

    if encomenda['estado'] not in ['pendente', 'confirmada']:
        flash('Esta encomenda já não pode ser cancelada')
    else:
        executar("UPDATE encomendas SET estado = 'cancelada' WHERE id = %s", (id,))
        mudar_estado_lotes(id, 'disponivel')
        flash('Encomenda cancelada')

    return voltar(id)


@encomendas_route.route('/encomendas/<int:id>/faturar', methods=['POST'])
def faturar(id):
    encomenda = buscar_encomenda(id)

    if encomenda['estado'] != 'confirmada':
        flash('Só se podem faturar encomendas confirmadas')
        return voltar(id)

    fatura_id = executar("INSERT INTO faturas (encomenda_id, data_fatura, valor) VALUES (%s, %s, %s)",
                         (id, date.today(), encomenda['valor_total']))
    executar("UPDATE encomendas SET estado = 'faturada' WHERE id = %s", (id,))
    mudar_estado_lotes(id, 'vendido')
    flash('Fatura gerada')
    return redirect(url_for('faturas.ver', id=fatura_id))
