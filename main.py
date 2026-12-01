from flask import Flask, render_template, request, redirect, url_for
from db import db
from models import Usuario
from flask_login import LoginManager, login_required, login_user, logout_user, current_user
import hashlib
from home_movies import HomePosters, Pesquisar

app = Flask(__name__)

lm = LoginManager(app)
lm.login_view = 'login'
app.secret_key = 'mosiastop' #Mudar chave

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.db'
db.init_app(app)

def hash(txt):
    hash_obj = hashlib.sha256(txt.encode('utf-8'))
    return hash_obj.hexdigest()

def PesquisarNoSite():
    nome_do_filme = request.args.get('pesquisaInput')

    if nome_do_filme:
        filme = Pesquisar(nome_do_filme)

        if filme['Response'] == 'False':
            print('Não achei o filme')
        else:
            return redirect(url_for('filme', nome=filme['Title']))

@lm.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

#Paginas principais ____________________________________________________________________________________________
@app.route('/')
def home():
    global filme_carregado
    movies = HomePosters()

    resultado = PesquisarNoSite()
    if resultado:
        return resultado
    return render_template('home.html', filmes=movies)

@app.route('/perfil', methods=['GET', 'POST'])
@login_required
def perfil():
    username = current_user.nome

    playlist = current_user.playlist

    resultado = PesquisarNoSite()
    if resultado:
        return resultado
    
    if request.method == 'POST':
        name = request.form['title']
        playlist = current_user.playlist

        playlist = [
            filme for filme in playlist if filme['title'] != name
        ]
        current_user.playlist = playlist
        db.session.commit()


    return render_template('perfil.html', nome=username, playlist=playlist)

@app.route('/filme/<nome>', methods=['GET', 'POST'])
def filme(nome):
    filme = Pesquisar(nome)
    if request.method == 'GET':
        resultado = PesquisarNoSite()
        if resultado:
            return resultado
        return render_template('movie_page.html', nome=filme['Title'], poster=filme['Poster'], plot=filme['Plot'])
    if request.method == 'POST':
        if current_user.is_authenticated:
            if current_user.playlist is None:
                current_user.playlist = []
            playlist_atual = list(current_user.playlist)
            playlist_atual.append({'title': filme['Title'], 'poster':filme['Poster']})
            current_user.playlist = playlist_atual
            db.session.commit()
            return redirect(url_for('perfil'))
        else:
            return redirect(url_for('login'))

#Paginas Secundarias _________________________________________________________________________________
@app.route('/login', methods=['GET', 'POST'])
def login():
    erro = False
    if request.method == 'GET':
        return render_template('login.html')
    elif request.method == 'POST':
        nome = request.form['nomeForm']
        senha = request.form['senhaForm']

        usuario = db.session.query(Usuario).filter_by(nome=nome, senha=hash(senha)).first()
        if not usuario:
            erro = True
            return render_template('login.html', erro=erro)
        login_user(usuario)
        return redirect(url_for('home'))
    

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'GET':
        return render_template('cadastro.html')
    elif request.method == 'POST':
        nome = request.form['nomeForm']
        senha = request.form['senhaForm']

        novo_usuario = Usuario(nome=nome, senha=hash(senha))
        db.session.add(novo_usuario)
        db.session.commit()

        login_user(novo_usuario)

        return redirect(url_for('home'))

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))
    

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)