from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from database.db import consultar, executar

depositos_route = Blueprint('depositos', __name__)


def id_utilizador():
    # id do utilizador que tem a sessão iniciada
    linha = consultar("SELECT id FROM utilizadores WHERE username = %s", (session.get('username'),))
    return linha[0]['id'] if linha else None


# READ: o cliente vê os seus depósitos, o operador vê todos
@depositos_route.route('/depositos')
def listar():
    sql = """
        SELECT d.*, t.cor, t.qualidade, p.nome AS ponto, u.username
        FROM depositos d
        JOIN tipos_vidro t ON t.id = d.tipos_vidro_id
        JOIN pontos_recolha p ON p.id = d.pontos_recolha_id
        JOIN utilizadores u ON u.id = d.utilizador_id
    """
    if session.get('role') == 'cliente':
        depositos = consultar(sql + " WHERE d.utilizador_id = %s ORDER BY d.id DESC", (id_utilizador(),))
    else:
        depositos = consultar(sql + " ORDER BY d.estado = 'pendente' DESC, d.id DESC")

    tipos = consultar("SELECT * FROM tipos_vidro ORDER BY cor")
    pontos = consultar("SELECT * FROM pontos_recolha ORDER BY nome")
    # pontos com coordenadas para o mapa
    mapa = [{'id': p['id'], 'nome': p['nome'], 'localizacao': p['localizacao'],
             'lat': float(p['latitude']), 'lng': float(p['longitude'])}
            for p in pontos if p.get('latitude') is not None and p.get('longitude') is not None]

    return render_template('depositos.html', depositos=depositos, tipos=tipos, pontos=pontos,
                           mapa=mapa, hoje=date.today())


# CREATE: registar um depósito
@depositos_route.route('/depositos/novo', methods=['POST'])
def novo():
    dados = request.form

    if not dados.get('ponto'):
        flash('Escolhe o ponto de recolha onde fizeste o depósito')
    elif float(dados['peso_kg']) <= 0:
        flash('O peso tem de ser maior que 0')
    elif dados['data_deposito'] > date.today().isoformat():
        flash('A data do depósito não pode ser no futuro')
    else:
        executar("""INSERT INTO depositos (utilizador_id, pontos_recolha_id, tipos_vidro_id, peso_kg, data_deposito)
                    VALUES (%s, %s, %s, %s, %s)""",
                 (id_utilizador(), dados['ponto'], dados['tipo'], dados['peso_kg'], dados['data_deposito']))
        flash('Depósito registado. Fica pendente até ser confirmado por um operador.')

    return redirect(url_for('depositos.listar'))


# ACEITAR: o operador confirma o depósito e o vidro entra em stock como um lote
@depositos_route.route('/depositos/aceitar/<int:id>', methods=['POST'])
def aceitar(id):
    deposito = consultar("SELECT * FROM depositos WHERE id = %s AND estado = 'pendente'", (id,))
    if not deposito:
        flash('Este depósito já foi tratado')
        return redirect(url_for('depositos.listar'))

    d = deposito[0]
    lote_id = executar("INSERT INTO lotes_vidro (tipos_vidro_id, pontos_recolha_id, peso_kg, data_recolha) VALUES (%s, %s, %s, %s)",
                       (d['tipos_vidro_id'], d['pontos_recolha_id'], d['peso_kg'], d['data_deposito']))
    executar("UPDATE depositos SET estado = 'aceite', lote_id = %s WHERE id = %s", (lote_id, id))
    flash(f'Depósito aceite e registado como lote #{lote_id}')
    return redirect(url_for('depositos.listar'))


# REJEITAR
@depositos_route.route('/depositos/rejeitar/<int:id>', methods=['POST'])
def rejeitar(id):
    executar("UPDATE depositos SET estado = 'rejeitado' WHERE id = %s AND estado = 'pendente'", (id,))
    flash('Depósito rejeitado')
    return redirect(url_for('depositos.listar'))
