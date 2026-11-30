from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from database.db import consultar, executar
pontos_route = Blueprint('pontos', __name__)


@pontos_route.route('/pontos')
def listar():
    pontos = consultar("""
        SELECT *, COALESCE(NULLIF(FRE_AB, ''), 'Sem freguesia') AS zona
        FROM pontos_recolha
        ORDER BY zona, TOP_MOD_1, PRSL_LOCAL
    """)
    return render_template('pontos.html', pontos=pontos)

@pontos_route.route('/pontos/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    if request.method == 'POST':
        dados = request.form
        executar("""UPDATE pontos_recolha
                    SET TPRS_DESC = %s, FRE_AB = %s, TOP_MOD_1 = %s, PRSL_LOCAL = %s
                    WHERE OBJECTID = %s""",
                 (dados['TPRS_DESC'], dados['FRE_AB'], dados['TOP_MOD_1'], dados['PRSL_LOCAL'], id))
        flash('Ponto de recolha atualizado')
        return redirect(url_for('pontos.listar'))

    ponto = consultar("SELECT * FROM pontos_recolha WHERE OBJECTID = %s", (id,))
    if not ponto:
        abort(404)
    return render_template('ponto_editar.html', ponto=ponto[0])


@pontos_route.route('/pontos/novo', methods=['POST'])
def novo():
    dados = request.form
    executar("INSERT INTO pontos_recolha (TPRS_DESC, FRE_AB, TOP_MOD_1, PRSL_LOCAL) VALUES (%s, %s, %s, %s)",
             (dados['TPRS_DESC'], dados['FRE_AB'], dados['TOP_MOD_1'], dados['PRSL_LOCAL']))
    flash('Ponto de recolha registado')
    return redirect(url_for('pontos.listar'))

@pontos_route.route('/pontos/apagar/<int:id>', methods=['POST'])
def apagar(id):
    if consultar("SELECT id FROM lotes_vidro WHERE pontos_recolha_id = %s LIMIT 1", (id,)):
        flash('Não é possível remover: este ponto de recolha ainda tem lotes de vidro associados')
        return redirect(url_for('pontos.listar'))
    if consultar("SELECT id FROM depositos WHERE pontos_recolha_id = %s LIMIT 1", (id,)):
        flash('Não é possível remover: este ponto de recolha tem depósitos de clientes registados')
        return redirect(url_for('pontos.listar'))
    executar("DELETE FROM pontos_recolha WHERE OBJECTID = %s", (id,))
    flash('Ponto de recolha apagado')
    return redirect(url_for('pontos.listar'))
