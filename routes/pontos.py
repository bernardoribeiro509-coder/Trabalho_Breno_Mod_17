from flask import Blueprint, render_template, request, redirect, url_for, flash

from database.db import consultar, executar

pontos_route = Blueprint('pontos', __name__)


@pontos_route.route('/pontos')
def listar():
    pontos = consultar("SELECT * FROM pontos_recolha ORDER BY nome")
    return render_template('pontos.html', pontos=pontos)


@pontos_route.route('/pontos/novo', methods=['POST'])
def novo():
    dados = request.form
    executar("INSERT INTO pontos_recolha (nome, localizacao, contacto, email) VALUES (%s, %s, %s, %s)",
             (dados['nome'], dados['localizacao'], dados['contacto'], dados['email']))
    flash('Ponto de recolha registado')
    return redirect(url_for('pontos.listar'))


@pontos_route.route('/pontos/apagar/<int:id>', methods=['POST'])
def apagar(id):
    executar("DELETE FROM pontos_recolha WHERE id = %s", (id,))
    flash('Ponto de recolha apagado')
    return redirect(url_for('pontos.listar'))
