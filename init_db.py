# allergieapp_flask/init_db.py

from app import app, db
from models import Personne, Food, Ingredient, Image, Consumption
import json
import os
from datetime import datetime, timezone
import time
from sqlalchemy.exc import OperationalError, ProgrammingError # Importe les exceptions spécifiques

DEFAULT_DATA_FILE = os.path.join(app.root_path, 'default_data.json')
UPLOAD_FOLDER = app.config['UPLOAD_FOLDER']

def wait_for_db(app_instance, max_retries=15, retry_delay=3): # Augmente les tentatives et le délai
    with app_instance.app_context():
        for i in range(max_retries):
            try:
                # Tente une opération simple et sûre pour vérifier la connexion et l'existence des tables
                # Utilise text() pour une requête brute, moins susceptible d'échouer si les mappers ne sont pas encore configurés
                db.session.execute(db.text("SELECT 1"))
                print(f"Connexion à la base de données réussie après {i+1} tentatives.")
                return True
            except (OperationalError, ProgrammingError) as e:
                print(f"Échec de la connexion à la base de données (tentative {i+1}/{max_retries}): {e}")
                if i < max_retries - 1:
                    print(f"Nouvelle tentative dans {retry_delay} secondes...")
                    time.sleep(retry_delay)
            except Exception as e:
                print(f"Une erreur inattendue est survenue lors de la connexion (tentative {i+1}/{max_retries}): {e}")
                if i < max_retries - 1:
                    print(f"Nouvelle tentative dans {retry_delay} secondes...")
                    time.sleep(retry_delay)
        print("CRITIQUE: Impossible de se connecter à la base de données après plusieurs tentatives. Abandon du script.")
        return False

with app.app_context():
    # Attendre que la base de données soit prête et que la connexion soit stable
    if not wait_for_db(app):
        print("Initialisation de la base de données annulée en raison de problèmes de connexion.")
        exit(1)

    print("Tentative de création/mise à jour des tables de la base de données...")
    db.create_all()
    print("Tables de base de données créées ou déjà existantes.")

    # Vérifier si la table Personne est vide pour déterminer si les données par défaut doivent être chargées
    if db.session.query(Personne).count() == 0:
        print("La base de données est vide. Chargement des données par défaut...")

        try:
            with open(DEFAULT_DATA_FILE, 'r', encoding='utf-8') as f:
                default_data = json.load(f)
            print(f"Fichier de données par défaut '{DEFAULT_DATA_FILE}' chargé avec succès.")
        except FileNotFoundError:
            print(f"ERREUR FATALE: Le fichier '{DEFAULT_DATA_FILE}' n'a pas été trouvé. Veuillez le créer.")
            default_data = {}
            # Il est crucial de s'arrêter ici si le fichier de données n'est pas trouvé
            exit(1)
        except json.JSONDecodeError as e:
            print(f"ERREUR FATALE: Le fichier '{DEFAULT_DATA_FILE}' n'est pas un JSON valide: {e}")
            default_data = {}
            exit(1)

        personne_map = {}
        ingredient_map = {}
        food_map = {}

        # --- Insertion des Personnes ---
        if 'personnes' in default_data:
            print("\n--- Début de l'insertion des Personnes ---")
            for p_data in default_data['personnes']:
                personne = Personne(name=p_data['name'], age=p_data.get('age'), description=p_data.get('description'))
                db.session.add(personne)
                db.session.flush() # Assure que l'ID est généré
                personne_map[personne.name] = personne
                print(f"  Personne '{personne.name}' (ID: {personne.id}) ajoutée.")
            db.session.commit()
            print(f"--- {len(personne_map)} personnes insérées. ---")
        else:
            print("\n--- Aucune section 'personnes' trouvée dans default_data.json. ---")


        # --- Insertion des Ingrédients ---
        if 'ingredients' in default_data:
            print("\n--- Début de l'insertion des Ingrédients ---")
            for i_data in default_data['ingredients']:
                ingredient = Ingredient.query.filter_by(name=i_data['name']).first()
                if not ingredient:
                    ingredient = Ingredient(name=i_data['name'], description=i_data.get('description'))
                    db.session.add(ingredient)
                    db.session.flush()
                    print(f"  Ingrédient '{ingredient.name}' (ID: {ingredient.id}) créé.")
                else:
                    print(f"  Ingrédient '{ingredient.name}' (ID: {ingredient.id}) déjà existant.")
                ingredient_map[ingredient.name] = ingredient
            db.session.commit()
            print(f"--- {len(ingredient_map)} ingrédients traités. ---")
        else:
            print("\n--- Aucune section 'ingredients' trouvée dans default_data.json. ---")


        # --- Insertion des Aliments (avec liaison aux Ingrédients) ---
        if 'foods' in default_data:
            print("\n--- Début de l'insertion des Aliments ---")
            for f_data in default_data['foods']:
                food = Food(name=f_data['name'], description=f_data.get('description'))
                
                if 'ingredients' in f_data and isinstance(f_data['ingredients'], list):
                    print(f"  Traitement des ingrédients pour l'aliment '{food.name}'...")
                    for ing_name in f_data['ingredients']:
                        ingredient = ingredient_map.get(ing_name)
                        if not ingredient:
                            # Si un ingrédient est référencé dans un plat mais pas dans la liste d'ingrédients principale
                            ingredient = Ingredient(name=ing_name) 
                            db.session.add(ingredient)
                            db.session.flush()
                            ingredient_map[ing_name] = ingredient
                            print(f"    Ingrédient '{ing_name}' créé car référencé dans l'aliment.")
                        else:
                            print(f"    Ingrédient '{ing_name}' trouvé dans la carte.")
                        food.ingredients.append(ingredient)
                else:
                    print(f"  Aucun ingrédient spécifié pour l'aliment '{food.name}'.")
                
                db.session.add(food)
                db.session.flush()
                food_map[food.name] = food
                print(f"  Aliment '{food.name}' (ID: {food.id}) ajouté.")
            db.session.commit()
            print(f"--- {len(food_map)} aliments insérés. ---")
        else:
            print("\n--- Aucune section 'foods' trouvée dans default_data.json. ---")


        # --- Insertion des Consommations (avec liaison aux Personnes et Aliments) ---
        if 'consumptions' in default_data:
            print("\n--- Début de l'insertion des Consommations ---")
            for i, c_data in enumerate(default_data['consumptions']):
                personne_name = c_data.get('personne_name')
                food_name = c_data.get('food_name')
                allergic_reaction = c_data.get('allergic_reaction')
                
                personne = personne_map.get(personne_name)
                food = food_map.get(food_name)

                if personne and food:
                    try:
                        consumption_date = datetime.fromisoformat(c_data.get('consumption_date', datetime.now(timezone.utc).isoformat()))
                    except ValueError as e:
                        print(f"  ERREUR: Consommation #{i+1} - Format de date invalide pour '{personne_name}' / '{food_name}': {e}. Consommation ignorée.")
                        continue # Passe à la prochaine consommation
                        
                    consumption = Consumption(
                        personne=personne,
                        food=food,
                        allergic_reaction=allergic_reaction,
                        consumption_date=consumption_date,
                        reaction_description=c_data.get('reaction_description')
                    )
                    db.session.add(consumption)
                    print(f"  Consommation #{i+1} pour '{personne_name}' et '{food_name}' ajoutée (Allergique: {allergic_reaction}).")
                else:
                    print(f"  AVERTISSEMENT: Consommation #{i+1} - Personne '{personne_name}' ou Aliment '{food_name}' non trouvé. Consommation ignorée.")
            db.session.commit()
            print(f"--- {len(default_data.get('consumptions', []))} consommations traitées. ---")
        else:
            print("\n--- Aucune section 'consumptions' trouvée dans default_data.json. ---")


        # --- Enregistrement des Images (si les fichiers sont déjà dans UPLOAD_FOLDER) ---
        if 'images' in default_data:
            print("\n--- Début du traitement des enregistrements d'images par défaut ---")
            os.makedirs(UPLOAD_FOLDER, exist_ok=True) # S'assurer que le dossier d'upload existe

            for i, img_data in enumerate(default_data['images']):
                filename = img_data['filename']
                food_name_for_image = img_data.get('food_name') # Peut être null si image non liée à un food
                
                food_for_image = food_map.get(food_name_for_image) if food_name_for_image else None
                
                dest_path = os.path.join(UPLOAD_FOLDER, filename)

                if os.path.exists(dest_path):
                    image_record = Image.query.filter_by(name=filename).first()
                    if not image_record:
                        if food_name_for_image and not food_for_image:
                            print(f"  AVERTISSEMENT: Image #{i+1} '{filename}' - Aliment '{food_name_for_image}' spécifié non trouvé. L'image sera insérée sans lien.")
                        
                        image_record = Image(
                            name=filename,
                            url=img_data['url'],
                            description=img_data.get('description', ''),
                            food_id=food_for_image.id if food_for_image else None
                        )
                        db.session.add(image_record)
                        print(f"  Enregistrement d'image '{filename}' créé en DB et lié à '{food_name_for_image}' (si trouvé).")
                    else:
                        print(f"  Enregistrement d'image '{filename}' déjà présent en DB. Fichier physique existe déjà.")
                else:
                    print(f"  AVERTISSEMENT: Image #{i+1} '{filename}' - Fichier physique non trouvé dans '{UPLOAD_FOLDER}'. Enregistrement DB ignoré.")
            db.session.commit()
            print("--- Traitement des enregistrements d'images terminé. ---")
        else:
            print("\n--- Aucune section 'images' trouvée dans default_data.json. ---")
        
        print("\nChargement des données par défaut TERMINÉ.")
    else:
        print("La base de données contient déjà des données. Le chargement par défaut est ignoré.")

    # La ligne suivante n'est plus nécessaire car db.create_all() est appelée plus tôt
    # print("Base de données initialisée : Tables créées ou déjà existantes.")
