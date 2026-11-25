from flask import Blueprint, render_template, request, redirect, url_for

login_route=Blueprint('login',__name__)

@login_route.route('/')
def login():
    return render_template('login.html')

@login_route.route('/login', methods=['POST'])
def do_login():
    email = request.form.get('logemail')
    password = request.form.get('logpass')
    # TODO: verificar email/password na base de dados
    return redirect(url_for('login.login'))

@login_route.route('/signup', methods=['POST'])
def do_signup():
    nome = request.form.get('signupname')
    email = request.form.get('signupemail')
    password = request.form.get('signuppass')
    # TODO: guardar o novo utilizador na base de dados
    return redirect(url_for('login.login'))
