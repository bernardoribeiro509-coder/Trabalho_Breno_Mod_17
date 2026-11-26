from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from database.db import consultar, executar

login_route = Blueprint('login', __name__)


@login_route.route('/')
def login():
    return render_template('login.html')


@login_route.route('/login', methods=['POST'])
def do_login():
    user = request.form['loguser']
    password = request.form['logpass']
    utilizador = consultar("SELECT * FROM utilizadores WHERE username = %s", (user,))

    # se o utilizador existe e a password está certa -> entra
    if utilizador and check_password_hash(utilizador[0]['password_hash'], password):
        session['username'] = user
        session['role'] = utilizador[0]['role']
        return redirect(url_for('home.home'))

    flash('Username ou password errados')
    return redirect(url_for('login.login'))


@login_route.route('/signup', methods=['POST'])
def do_signup():
    user = request.form['signupname']
    password = request.form['signuppass']
    role = request.form['signuprole']

    if role not in ['operador', 'cliente']:  # ninguém se pode registar como admin
        role = 'operador'
    if not consultar("SELECT id FROM utilizadores WHERE role = 'admin'"):  # o primeiro fica admin
        role = 'admin'

    if consultar("SELECT id FROM utilizadores WHERE username = %s", (user,)):
        flash('Esse username já existe')
    else:
        # a password é guardada encriptada (hash)
        executar("INSERT INTO utilizadores (username, password_hash, role) VALUES (%s, %s, %s)",
                 (user, generate_password_hash(password), role))
        flash(f'Conta criada como {role}. Já podes fazer login.')

    return redirect(url_for('login.login'))


@login_route.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login.login'))
