from flask import Blueprint, render_template, request, redirect, url_for, flash

from database.db import consultar, executar

tipos_route = Blueprint('tipos', __name__)


@tipos_route.route('/tipos')
def listar():
    tipos = consultar("SELECT * FROM tipos_vidro ORDER BY cor")
    return render_template('tipos.html', tipos=tipos)


@tipos_route.route('/tipos/novo', methods=['POST'])
def novo():
    dados = request.form
    executar("INSERT INTO tipos_vidro (cor, qualidade, descricao) VALUES (%s, %s, %s)",
             (dados['cor'], dados['qualidade'], dados['descricao']))
    flash('Tipo de vidro registado')
    return redirect(url_for('tipos.listar'))


@tipos_route.route('/tipos/apagar/<int:id>', methods=['POST'])
def apagar(id):
    executar("DELETE FROM tipos_vidro WHERE id = %s", (id,))
    flash('Tipo de vidro apagado')
    return redirect(url_for('tipos.listar'))
