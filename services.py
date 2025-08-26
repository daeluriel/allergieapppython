# allergieapp_flask/services.py

from app import db # Importe l'instance de base de données depuis app.py
from models import Personne, Food, Ingredient, Image, Consumption # Importe tous les modèles
from datetime import datetime
import os # Pour la gestion des fichiers (images)
from werkzeug.utils import secure_filename # Pour sécuriser les noms de fichiers
# send_from_directory n'est PAS importé ici car il doit être appelé depuis la route.


# --- Classe DTO pour la réponse d'allergie ---
class AllergyCheckResponse:
    def __init__(self, is_allergic, food_id=None, food_name=None, message=""):
        self.is_allergic = is_allergic
        self.food_id = food_id
        self.food_name = food_name
        self.message = message

    def to_dict(self):
        return {
            'isAllergic': self.is_allergic,
            'foodId': self.food_id,
            'foodName': self.food_name,
            'message': self.message
        }

# --- Service pour l'entité Personne ---
class PersonneService:
    @staticmethod
    def get_all_personnes():
        return Personne.query.all()

    @staticmethod
    def get_personne_by_id(personne_id):
        return Personne.query.get(personne_id)

    @staticmethod
    def create_personne(data):
        new_personne = Personne(
            name=data['name'],
            age=data.get('age'),
            description=data.get('description')
        )
        db.session.add(new_personne)
        db.session.commit()
        return new_personne

    @staticmethod
    def update_personne(personne_id, data):
        personne = Personne.query.get(personne_id)
        if personne:
            personne.name = data.get('name', personne.name)
            personne.age = data.get('age', personne.age)
            personne.description = data.get('description', personne.description)
            db.session.commit()
        return personne

    @staticmethod
    def delete_personne(personne_id):
        personne = Personne.query.get(personne_id)
        if personne:
            db.session.delete(personne)
            db.session.commit()
            return True
        return False

# --- Service pour l'entité Food ---
class FoodService:
    @staticmethod
    def get_all_foods():
        return Food.query.all()

    @staticmethod
    def get_food_by_id(food_id):
        return Food.query.get(food_id)

    @staticmethod
    def create_food(data):
        new_food = Food(
            name=data['name'],
            description=data.get('description')
        )
        # Gérer les ingrédients
        if 'ingredients' in data and isinstance(data['ingredients'], list):
            for ingredient_data in data['ingredients']:
                ingredient_name = ingredient_data.get('name')
                if ingredient_name:
                    ingredient = Ingredient.query.filter_by(name=ingredient_name).first()
                    if ingredient is None:
                        ingredient = Ingredient(name=ingredient_name, description=ingredient_data.get('description'))
                        db.session.add(ingredient)
                    new_food.ingredients.append(ingredient)

        db.session.add(new_food)
        db.session.commit()
        return new_food

    @staticmethod
    def update_food(food_id, data):
        food = Food.query.get(food_id)
        if food:
            food.name = data.get('name', food.name)
            food.description = data.get('description', food.description)

            if 'ingredients' in data and isinstance(data['ingredients'], list):
                food.ingredients.clear()
                for ingredient_data in data['ingredients']:
                    ingredient_name = ingredient_data.get('name')
                    if ingredient_name:
                        ingredient = Ingredient.query.filter_by(name=ingredient_name).first()
                        if ingredient is None:
                            ingredient = Ingredient(name=ingredient_name, description=ingredient_data.get('description'))
                            db.session.add(ingredient)
                        food.ingredients.append(ingredient)
            db.session.commit()
        return food

    @staticmethod
    def delete_food(food_id):
        food = Food.query.get(food_id)
        if food:
            db.session.delete(food)
            db.session.commit()
            return True
        return False

# --- Service pour l'entité Ingredient ---
class IngredientService:
    @staticmethod
    def get_all_ingredients():
        return Ingredient.query.all()

    @staticmethod
    def get_ingredient_by_id(ingredient_id):
        return Ingredient.query.get(ingredient_id)

    @staticmethod
    def create_ingredient(data):
        name = data.get('name')
        if not name:
            return None, "Le nom de l'ingrédient est requis."
        
        existing_ingredient = Ingredient.query.filter_by(name=name).first()
        if existing_ingredient:
            return None, "Un ingrédient avec ce nom existe déjà."

        new_ingredient = Ingredient(
            name=name,
            description=data.get('description')
        )
        db.session.add(new_ingredient)
        db.session.commit()
        return new_ingredient, None # Retourne l'objet et pas d'erreur

    @staticmethod
    def update_ingredient(ingredient_id, data):
        ingredient = Ingredient.query.get(ingredient_id)
        if ingredient:
            ingredient.name = data.get('name', ingredient.name)
            ingredient.description = data.get('description', ingredient.description)
            db.session.commit()
        return ingredient

    @staticmethod
    def delete_ingredient(ingredient_id):
        ingredient = Ingredient.query.get(ingredient_id)
        if ingredient:
            db.session.delete(ingredient)
            db.session.commit()
            return True
        return False

# --- Service pour l'entité Image ---
class ImageService:
    def __init__(self, upload_folder):
        self.upload_folder = upload_folder

    def upload_image(self, file, food_id=None, description=""):
        if file.filename == '':
            return None, "Nom de fichier vide."
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(self.upload_folder, filename)
        file.save(filepath)

        food = None
        if food_id:
            food = Food.query.get(food_id)
            if food is None:
                # Supprimer le fichier car l'aliment n'existe pas
                os.remove(filepath)
                return None, "Aliment spécifié non trouvé."

        new_image = Image(
            name=filename,
            url=f'/api/images/download/{filename}',
            description=description,
            food_id=food.id if food else None
        )
        db.session.add(new_image)
        db.session.commit()
        return new_image, None

    @staticmethod
    def get_all_images():
        return Image.query.all()

    @staticmethod
    def get_image_by_id(image_id):
        return Image.query.get(image_id)

    @staticmethod
    def get_image_filepath(filename, upload_folder): # RENOMMÉ ET MODIFIÉ
        image_record = Image.query.filter_by(name=filename).first()
        if image_record and os.path.exists(os.path.join(upload_folder, filename)):
            return filename # Retourne le nom du fichier si l'enregistrement existe et le fichier physique est là
        return None # Image non trouvée dans la DB ou fichier physique manquant

    @staticmethod
    def delete_image(image_id, upload_folder):
        image = Image.query.get(image_id)
        if image:
            filepath = os.path.join(upload_folder, image.name)
            if os.path.exists(filepath):
                os.remove(filepath) # Supprimer le fichier physique

            db.session.delete(image)
            db.session.commit()
            return True
        return False

# --- Service pour l'entité Consumption et la Logique d'Allergie ---
class ConsumptionService:
    @staticmethod
    def get_all_consumptions():
        return Consumption.query.all()

    @staticmethod
    def get_consumption_by_id(consumption_id):
        return Consumption.query.get(consumption_id)

    @staticmethod
    def create_consumption(data):
        personne_id = data.get('personne_id')
        food_id = data.get('food_id')
        allergic_reaction = data.get('allergic_reaction')

        if personne_id is None or food_id is None or allergic_reaction is None:
            return None, "personne_id, food_id et allergic_reaction sont requis."

        personne = Personne.query.get(personne_id)
        food = Food.query.get(food_id)

        if personne is None:
            return None, "Personne non trouvée."
        if food is None:
            return None, "Aliment non trouvé."

        consumption_date_str = data.get('consumption_date', datetime.utcnow().isoformat())
        try:
            consumption_date = datetime.fromisoformat(consumption_date_str)
        except ValueError:
            return None, "Format de date de consommation invalide. Utilisez ISO 8601 (YYYY-MM-DDTHH:MM:SS)."

        new_consumption = Consumption(
            personne=personne,
            food=food,
            consumption_date=consumption_date,
            allergic_reaction=allergic_reaction,
            reaction_description=data.get('reaction_description')
        )
        
        db.session.add(new_consumption)
        db.session.commit()
        return new_consumption, None

    @staticmethod
    def update_consumption(consumption_id, data):
        consumption = Consumption.query.get(consumption_id)
        if consumption:
            if 'personne_id' in data:
                personne = Personne.query.get(data['personne_id'])
                if personne is None: return None, "Personne non trouvée."
                consumption.personne = personne
            if 'food_id' in data:
                food = Food.query.get(data['food_id'])
                if food is None: return None, "Aliment non trouvé."
                consumption.food = food
            
            if 'consumption_date' in data:
                try:
                    consumption.consumption_date = datetime.fromisoformat(data['consumption_date'])
                except ValueError:
                    return None, "Format de date de consommation invalide. Utilisez ISO 8601 (YYYY-MM-DDTHH:MM:SS)."

            consumption.allergic_reaction = data.get('allergic_reaction', consumption.allergic_reaction)
            consumption.reaction_description = data.get('reaction_description', consumption.reaction_description)
            
            db.session.commit()
            return consumption, None
        return None, "Consommation non trouvée."

    @staticmethod
    def delete_consumption(consumption_id):
        consumption = Consumption.query.get(consumption_id)
        if consumption:
            db.session.delete(consumption)
            db.session.commit()
            return True
        return False

    # --- Logique d'Allergie ---
    @staticmethod
    def check_allergy_to_food(personne_id, food_id):
        personne = Personne.query.get(personne_id)
        food = Food.query.get(food_id)

        if personne is None:
            return AllergyCheckResponse(False, food_id=food_id, food_name=food.name if food else None, message=f"Personne avec l'ID {personne_id} non trouvée.").to_dict()

        if food is None:
            return AllergyCheckResponse(False, food_id=food_id, message=f"Aliment avec l'ID {food_id} non trouvé.").to_dict()

        consumptions = Consumption.query.filter_by(personne_id=personne_id, food_id=food_id).all()
        total_consumptions = len(consumptions)

        if total_consumptions == 0:
            return AllergyCheckResponse(False, food.id, food.name, f"Aucune consommation enregistrée pour {food.name} par {personne.name}.").to_dict()

        allergic_consumptions = sum(1 for c in consumptions if c.allergic_reaction)
        
        probability = (allergic_consumptions / total_consumptions) if total_consumptions > 0 else 0

        if probability >= 0.8:
            return AllergyCheckResponse(True, food.id, food.name, f"{personne.name} est très probablement allergique à {food.name} (probabilité: {probability:.1%}).").to_dict()
        else:
            return AllergyCheckResponse(False, food.id, food.name, f"{personne.name} n'est pas considéré(e) comme allergique à {food.name} (probabilité: {probability:.1%}).").to_dict()
