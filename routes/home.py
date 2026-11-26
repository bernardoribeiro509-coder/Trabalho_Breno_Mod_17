from flask import Blueprint, render_template

from database.db import consultar

home_route = Blueprint('home', __name__)


@home_route.route('/home')
def home():
    lotes = consultar("SELECT COUNT(*) AS n, COALESCE(SUM(peso_kg), 0) AS kg FROM lotes_vidro WHERE estado = 'disponivel'")
    pendentes = consultar("SELECT COUNT(*) AS n FROM encomendas WHERE estado IN ('pendente', 'confirmada')")
    por_pagar = consultar("SELECT COALESCE(SUM(valor), 0) AS total FROM faturas WHERE data_pagamento IS NULL")
    linhas = consultar("SELECT nome, localizacao, contacto, latitude, longitude FROM pontos_recolha ORDER BY nome")
    pontos = [{'nome': p['nome'], 'localizacao': p['localizacao'], 'contacto': p['contacto'],'lat': float(p['latitude']) if p['latitude'] is not None else None,'lng': float(p['longitude']) if p['longitude'] is not None else None}for p in linhas]
    return render_template('index.html', lotes=lotes[0], pendentes=pendentes[0]['n'],por_pagar=por_pagar[0]['total'], pontos=pontos)
