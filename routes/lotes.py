from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort

from database.db import consultar, executar

lotes_route = Blueprint('lotes', __name__)

@lotes_route.route('/lotes')
def listar():
    lotes = consultar("""
        SELECT l.*, t.cor, t.qualidade, CONCAT_WS(' - ', p.TOP_MOD_1, p.PRSL_LOCAL, p.FRE_AB) AS ponto
        FROM lotes_vidro l
        JOIN tipos_vidro t ON t.id = l.tipos_vidro_id
        JOIN pontos_recolha p ON p.OBJECTID = l.pontos_recolha_id
        ORDER BY l.id DESC
    """)
    tipos = consultar("SELECT * FROM tipos_vidro")
    pontos = consultar("""SELECT OBJECTID AS id, CONCAT_WS(' - ', TOP_MOD_1, PRSL_LOCAL, FRE_AB) AS nome
                          FROM pontos_recolha ORDER BY TOP_MOD_1""")
    return render_template('lotes.html', lotes=lotes, tipos=tipos, pontos=pontos, hoje=date.today())

@lotes_route.route('/lotes/novo', methods=['POST'])
def novo():
    dados = request.form

    if float(dados['peso_kg']) <= 0:
        flash('O peso tem de ser maior que 0')
    else:
        executar("INSERT INTO lotes_vidro (tipos_vidro_id, pontos_recolha_id, peso_kg, data_recolha) VALUES (%s, %s, %s, %s)",
                 (dados['tipo'], dados['ponto'], dados['peso_kg'], dados['data_recolha']))
        flash('Lote registado')

    return redirect(url_for('lotes.listar'))

@lotes_route.route('/lotes/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    if request.method == 'POST':
        dados = request.form

        if float(dados['peso_kg']) <= 0:
            flash('O peso tem de ser maior que 0')
        else:
            executar("""UPDATE lotes_vidro
                        SET tipos_vidro_id = %s, pontos_recolha_id = %s, peso_kg = %s, data_recolha = %s, estado = %s
                        WHERE id = %s""",
                     (dados['tipo'], dados['ponto'], dados['peso_kg'], dados['data_recolha'], dados['estado'], id))
            flash('Lote atualizado')
            return redirect(url_for('lotes.listar'))

    lote = consultar("SELECT * FROM lotes_vidro WHERE id = %s", (id,))
    if not lote:
        abort(404)

    tipos = consultar("SELECT * FROM tipos_vidro")
    pontos = consultar("""SELECT OBJECTID AS id, CONCAT_WS(' - ', TOP_MOD_1, PRSL_LOCAL, FRE_AB) AS nome
                          FROM pontos_recolha ORDER BY TOP_MOD_1""")
    return render_template('lote_editar.html', lote=lote[0], tipos=tipos, pontos=pontos)

@lotes_route.route('/lotes/apagar/<int:id>', methods=['POST'])
def apagar(id):
    executar("DELETE FROM lotes_vidro WHERE id = %s", (id,))
    flash('Lote apagado')
    return redirect(url_for('lotes.listar'))
