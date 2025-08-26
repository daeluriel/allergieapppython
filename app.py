# allergieapp_flask/app.py

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config
import os

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)

# Création du dossier uploads s'il n'existe pas
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Import des modèles et des routes APRES l'initialisation de 'db' et 'app'
# Cela évite les problèmes d'import circulaire.
# Les modèles doivent être importés pour que SQLAlchemy les connaisse lors de db.create_all().
from models import Personne, Food, Ingredient, Image, Consumption

# Importe toutes les routes définies dans routes.py pour les enregistrer auprès de l'application Flask.
from routes import *

# Exemple de route de base pour vérifier que l'app fonctionne.
# Cette route est souvent accessible via http://localhost:8080/
@app.route('/')
def index():
    return "Bienvenue sur l'API AllergieApp (Flask) !"

# Ce bloc s'exécute lorsque app.py est exécuté directement.
# Dans un environnement Docker Compose, la commande dans docker-compose.yml
# s'occupe du démarrage et de l'initialisation de la DB via init_db.py.
if __name__ == '__main__':
    # Le code db.create_all() a été déplacé dans init_db.py
    # pour une meilleure gestion du timing de démarrage dans Docker Compose.
    app.run(host='0.0.0.0', port=5000)