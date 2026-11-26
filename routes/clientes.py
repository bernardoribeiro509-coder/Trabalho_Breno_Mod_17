from flask import Blueprint, render_template, request, redirect, url_for, flash

from database.db import consultar, executar

clientes_route = Blueprint('clientes', __name__)


@clientes_route.route('/clientes')
def listar():
    clientes = consultar("SELECT * FROM clientes ORDER BY nome")
    return render_template('clientes.html', clientes=clientes)


@clientes_route.route('/clientes/novo', methods=['POST'])
def novo():
    dados = request.form
    nif = dados['nif'] or None  # vazio fica NULL (o NIF é único)

    if nif and (not nif.isdigit() or len(nif) != 9):
        flash('O NIF tem de ter 9 números')
    else:
        executar("INSERT INTO clientes (nome, empresa, nif, email, telefone) VALUES (%s, %s, %s, %s, %s)",
                 (dados['nome'], dados['empresa'], nif, dados['email'], dados['telefone']))
        flash('Cliente registado')

    return redirect(url_for('clientes.listar'))


@clientes_route.route('/clientes/apagar/<int:id>', methods=['POST'])
def apagar(id):
    executar("DELETE FROM clientes WHERE id = %s", (id,))
    flash('Cliente apagado')
    return redirect(url_for('clientes.listar'))
