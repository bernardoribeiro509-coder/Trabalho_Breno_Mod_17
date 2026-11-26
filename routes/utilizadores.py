from flask import Blueprint, render_template, request, redirect, url_for, flash

from database.db import consultar, executar

utilizadores_route = Blueprint('utilizadores', __name__)


# só o admin chega aqui (ver app.py)
@utilizadores_route.route('/utilizadores')
def listar():
    utilizadores = consultar("SELECT id, username, role FROM utilizadores ORDER BY username")
    return render_template('utilizadores.html', utilizadores=utilizadores)


@utilizadores_route.route('/utilizadores/<int:id>/role', methods=['POST'])
def mudar_role(id):
    role = request.form['role']

    if role not in ['cliente', 'operador', 'admin']:
        flash('Role inválida')
    else:
        executar("UPDATE utilizadores SET role = %s WHERE id = %s", (role, id))
        flash('Role atualizada')

    return redirect(url_for('utilizadores.listar'))
