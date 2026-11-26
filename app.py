from flask import Flask, render_template, request, session, redirect, url_for, flash

from routes.login import login_route
from routes.home import home_route
from routes.pontos import pontos_route
from routes.tipos import tipos_route
from routes.lotes import lotes_route
from routes.clientes import clientes_route
from routes.encomendas import encomendas_route
from routes.faturas import faturas_route
from routes.utilizadores import utilizadores_route

app = Flask(__name__)
app.secret_key = "uma-chave-secreta"  # necessário para a session e o flash

for rota in [login_route, home_route, pontos_route, tipos_route, lotes_route,
             clientes_route, encomendas_route, faturas_route, utilizadores_route]:
    app.register_blueprint(rota)


def voltar():
    # volta para a página anterior
    return redirect(request.referrer or url_for('home.home'))


# PERMISSÕES: corre antes de cada página
@app.before_request
def verificar_permissoes():
    pagina = request.endpoint or ''
    role = session.get('role')

    # sem login só se pode ver a página de login
    if not role and pagina not in ['login.login', 'login.do_login', 'login.do_signup', 'static']:
        return redirect(url_for('login.login'))

    # o cliente só pode ver o início e os lotes
    if role == 'cliente' and pagina not in ['home.home', 'lotes.listar', 'login.logout', 'static']:
        flash('Não tens permissão para esta página')
        return voltar()

    # só o admin pode apagar e gerir utilizadores
    if role != 'admin' and (pagina.endswith('.apagar') or pagina.startswith('utilizadores.')):
        flash('Só o admin pode fazer isto')
        return voltar()


# ERROS: se alguma coisa falhar, mostra uma mensagem em vez de rebentar
@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    return render_template('erro.html', mensagem='Página não encontrada.'), 404


@app.errorhandler(Exception)
def erro_geral(erro):
    if request.method == 'POST':
        flash(f'Não foi possível fazer esta operação: {erro}')
        return voltar()
    return render_template('erro.html', mensagem=f'Ocorreu um erro: {erro}'), 500


if __name__ == "__main__":
    app.run(debug=True)
