import os
from dotenv import load_dotenv

load_dotenv() # Charge les variables d'environnement du fichier .env

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'une-cle-secrete-par-defaut-tres-secrete'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'postgresql://user:password@localhost:5432/allergiedb'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'uploads'
    # Convertir FLASK_DEBUG en booléen
    FLASK_DEBUG = os.environ.get('FLASK_DEBUG', '0') == '1'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024 # 16 MB max upload size