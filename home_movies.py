import requests, random, json

filmes = [
    'tt0076759', #Star Wars IV
    "tt0111161",  # Um Sonho de Liberdade
    "tt0068646",  # O Poderoso Chefão
    "tt0468569",  # Batman: O Cavaleiro das Trevas
    "tt0109830",  # Forrest Gump
    "tt0133093",  # Matrix
    "tt0120737",  # Senhor dos Anéis
    "tt1375666",  # A Origem
    "tt0083658",  # Blade Runner
    "tt1490017",  # The Lego Movie
    "tt4589218",  # Five Nights at Freddy's
    "tt0848228",  # The Avengers
]

def HomePosters():
    random.shuffle(filmes)
    filmes_dicio = []
    for filme in filmes:
        req = requests.get(f'http://www.omdbapi.com/?i={filme}&apikey=b407c13d')
        cada_filme = json.loads(req.text)
        filmes_dicio.append(cada_filme)
    return filmes_dicio
    
def Pesquisar(nome):
    req = requests.get(f'http://www.omdbapi.com/?t={nome}&apikey=b407c13d')
    filme = json.loads(req.text)
    return filme
