from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from database.db import consultar, executar
pontos_route = Blueprint('pontos', __name__)


@pontos_route.route('/pontos')
def listar():
    pontos = consultar("SELECT * FROM pontos_recolha ORDER BY nome")
    return render_template('pontos.html', pontos=pontos)


# UPDATE: editar os dados do ponto de recolha
@pontos_route.route('/pontos/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    if request.method == 'POST':
        dados = request.form
        executar("""UPDATE pontos_recolha
                    SET nome = %s, localizacao = %s, contacto = %s, email = %s
                    WHERE id = %s""",
                 (dados['nome'], dados['localizacao'], dados['contacto'], dados['email'], id))
        flash('Ponto de recolha atualizado')
        return redirect(url_for('pontos.listar'))

    ponto = consultar("SELECT * FROM pontos_recolha WHERE id = %s", (id,))
    if not ponto:
        abort(404)
    return render_template('ponto_editar.html', ponto=ponto[0])


@pontos_route.route('/pontos/novo', methods=['POST'])
def novo():
    dados = request.form
    executar("INSERT INTO pontos_recolha (nome, localizacao, contacto, email) VALUES (%s, %s, %s, %s)",
             (dados['nome'], dados['localizacao'], dados['contacto'], dados['email']))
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
    executar("DELETE FROM pontos_recolha WHERE id = %s", (id,))
    flash('Ponto de recolha apagado')
    return redirect(url_for('pontos.listar'))
