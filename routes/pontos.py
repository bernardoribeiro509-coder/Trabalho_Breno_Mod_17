from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from database.db import consultar, executar
pontos_route = Blueprint('pontos', __name__)


def dentro_da_aml(latitude, longitude):
    # só se aceitam pontos dentro da Área Metropolitana de Lisboa
    return 38.40 <= float(latitude) <= 39.07 and -9.53 <= float(longitude) <= -8.70


@pontos_route.route('/pontos')
def listar():
    pontos = consultar("SELECT * FROM pontos_recolha ORDER BY nome")
    mapa = [{'nome': p['nome'], 'localizacao': p['localizacao'],'lat': float(p['latitude']), 'lng': float(p['longitude']),'apagar': url_for('pontos.apagar', id=p['id']),'editar': url_for('pontos.editar', id=p['id'])}for p in pontos if p.get('latitude') is not None and p.get('longitude') is not None]
    return render_template('pontos.html', pontos=pontos, mapa=mapa)


# UPDATE: editar os dados e mudar o local no mapa
@pontos_route.route('/pontos/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):
    if request.method == 'POST':
        dados = request.form
        latitude = dados.get('latitude') or None
        longitude = dados.get('longitude') or None

        if not latitude or not longitude:
            flash('Carrega no mapa para escolher onde fica o ponto de recolha')
        elif not dentro_da_aml(latitude, longitude):
            flash('O ponto de recolha tem de ficar na Área Metropolitana de Lisboa')
        else:
            executar("""UPDATE pontos_recolha
                        SET nome = %s, localizacao = %s, contacto = %s, email = %s, latitude = %s, longitude = %s
                        WHERE id = %s""",
                     (dados['nome'], dados['localizacao'], dados['contacto'], dados['email'],
                      float(latitude), float(longitude), id))
            flash('Ponto de recolha atualizado')
            return redirect(url_for('pontos.listar'))

    ponto = consultar("SELECT * FROM pontos_recolha WHERE id = %s", (id,))
    if not ponto:
        abort(404)
    p = ponto[0]
    coords = [float(p['latitude']), float(p['longitude'])] if p['latitude'] is not None else None
    return render_template('ponto_editar.html', ponto=p, coords=coords)


@pontos_route.route('/pontos/novo', methods=['POST'])
def novo():
    dados = request.form
    latitude = dados.get('latitude') or None
    longitude = dados.get('longitude') or None
    if not latitude or not longitude:
        flash('Carrega no mapa para escolher onde fica o ponto de recolha')
        return redirect(url_for('pontos.listar'))

    if not dentro_da_aml(latitude, longitude):
        flash('O ponto de recolha tem de ficar na Área Metropolitana de Lisboa')
        return redirect(url_for('pontos.listar'))

    executar("INSERT INTO pontos_recolha (nome, localizacao, contacto, email, latitude, longitude) "
             "VALUES (%s, %s, %s, %s, %s, %s)",
             (dados['nome'], dados['localizacao'], dados['contacto'], dados['email'], float(latitude), float(longitude)))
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
