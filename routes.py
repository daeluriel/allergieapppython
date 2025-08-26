# allergieapp_flask/routes.py

from app import app, db
# Importe les classes de modèles pour les utiliser dans les to_dict() si les services ne les retournent pas déjà formatés
from models import Personne, Food, Ingredient, Image, Consumption
from services import PersonneService, FoodService, IngredientService, ImageService, ConsumptionService, AllergyCheckResponse # Importe tous les services
from flask import request, jsonify, send_from_directory # send_from_directory pour les fichiers
from datetime import datetime
import os # Pour les chemins de fichiers

# Initialise les services avec les dépendances nécessaires
# Pour ImageService, on lui passe le chemin d'upload configuré dans app.py
image_service = ImageService(app.config['UPLOAD_FOLDER'])

# --- Personne Endpoints ---

@app.route('/api/personnes', methods=['GET'])
def get_all_personnes():
    personnes = PersonneService.get_all_personnes()
    return jsonify([p.to_dict() for p in personnes])

@app.route('/api/personnes/<int:personne_id>', methods=['GET'])
def get_personne_by_id(personne_id):
    personne = PersonneService.get_personne_by_id(personne_id)
    if personne is None:
        return jsonify({'message': 'Personne non trouvée'}), 404
    return jsonify(personne.to_dict())

@app.route('/api/personnes', methods=['POST'])
def create_personne():
    data = request.get_json()
    if not data or not 'name' in data:
        return jsonify({'message': 'Le nom est requis'}), 400
    new_personne = PersonneService.create_personne(data)
    return jsonify(new_personne.to_dict()), 201

@app.route('/api/personnes/<int:personne_id>', methods=['PUT'])
def update_personne(personne_id):
    data = request.get_json()
    updated_personne = PersonneService.update_personne(personne_id, data)
    if updated_personne is None:
        return jsonify({'message': 'Personne non trouvée'}), 404
    return jsonify(updated_personne.to_dict())

@app.route('/api/personnes/<int:personne_id>', methods=['DELETE'])
def delete_personne(personne_id):
    deleted = PersonneService.delete_personne(personne_id)
    if not deleted:
        return jsonify({'message': 'Personne non trouvée'}), 404
    return jsonify({'message': 'Personne supprimée avec succès'}), 204

# --- Food Endpoints ---

@app.route('/api/foods', methods=['GET'])
def get_all_foods():
    foods = FoodService.get_all_foods()
    return jsonify([f.to_dict(include_ingredients=True, include_images=True) for f in foods])

@app.route('/api/foods/<int:food_id>', methods=['GET'])
def get_food_by_id(food_id):
    food = FoodService.get_food_by_id(food_id)
    if food is None:
        return jsonify({'message': 'Aliment non trouvé'}), 404
    return jsonify(food.to_dict(include_ingredients=True, include_images=True))

@app.route('/api/foods', methods=['POST'])
def create_food():
    data = request.get_json()
    if not data or not 'name' in data:
        return jsonify({'message': 'Le nom de l\'aliment est requis'}), 400
    new_food = FoodService.create_food(data)
    return jsonify(new_food.to_dict(include_ingredients=True)), 201

@app.route('/api/foods/<int:food_id>', methods=['PUT'])
def update_food(food_id):
    data = request.get_json()
    updated_food = FoodService.update_food(food_id, data)
    if updated_food is None:
        return jsonify({'message': 'Aliment non trouvé'}), 404
    return jsonify(updated_food.to_dict(include_ingredients=True))

@app.route('/api/foods/<int:food_id>', methods=['DELETE'])
def delete_food(food_id):
    deleted = FoodService.delete_food(food_id)
    if not deleted:
        return jsonify({'message': 'Aliment non trouvé'}), 404
    return jsonify({'message': 'Aliment supprimé avec succès'}), 204

# --- Ingredient Endpoints ---

@app.route('/api/ingredients', methods=['GET'])
def get_all_ingredients():
    ingredients = IngredientService.get_all_ingredients()
    return jsonify([i.to_dict() for i in ingredients])

@app.route('/api/ingredients/<int:ingredient_id>', methods=['GET'])
def get_ingredient_by_id(ingredient_id):
    ingredient = IngredientService.get_ingredient_by_id(ingredient_id)
    if ingredient is None:
        return jsonify({'message': 'Ingrédient non trouvé'}), 404
    return jsonify(ingredient.to_dict())

@app.route('/api/ingredients', methods=['POST'])
def create_ingredient():
    data = request.get_json()
    new_ingredient, error_message = IngredientService.create_ingredient(data)
    if error_message:
        return jsonify({'message': error_message}), 400 if "requis" in error_message else 409
    return jsonify(new_ingredient.to_dict()), 201

@app.route('/api/ingredients/<int:ingredient_id>', methods=['PUT'])
def update_ingredient(ingredient_id):
    data = request.get_json()
    updated_ingredient = IngredientService.update_ingredient(ingredient_id, data)
    if updated_ingredient is None:
        return jsonify({'message': 'Ingrédient non trouvé'}), 404
    return jsonify(updated_ingredient.to_dict())

@app.route('/api/ingredients/<int:ingredient_id>', methods=['DELETE'])
def delete_ingredient(ingredient_id):
    deleted = IngredientService.delete_ingredient(ingredient_id)
    if not deleted:
        return jsonify({'message': 'Ingrédient non trouvé'}), 404
    return jsonify({'message': 'Ingrédient supprimé avec succès'}), 204

# --- Image Endpoints ---

@app.route('/api/images/upload', methods=['POST'])
def upload_image():
    if 'file' not in request.files:
        return jsonify({'message': 'Aucun fichier fourni'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'message': 'Nom de fichier vide'}), 400

    food_id = request.form.get('food_id')
    description = request.form.get('description', '')

    new_image, error_message = image_service.upload_image(file, int(food_id) if food_id else None, description)
    
    if error_message:
        # Gérer les erreurs spécifiques renvoyées par le service
        if "Aliment spécifié non trouvé" in error_message:
            return jsonify({'message': error_message}), 404
        return jsonify({'message': error_message}), 400 # Pour les autres erreurs de validation
    
    return jsonify(new_image.to_dict()), 201

@app.route('/api/images/download/<filename>', methods=['GET'])
def download_image(filename):
    # send_from_directory est une fonction Flask qui sert le fichier
    # Le service vérifie l'existence, la route sert le fichier.
    filepath_to_serve = image_service.get_image_filepath(filename, app.config['UPLOAD_FOLDER'])
    if filepath_to_serve is None:
        return jsonify({'message': 'Image non trouvée'}), 404
    
    try:
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    except Exception as e:
        return jsonify({'message': f"Erreur lors du téléchargement de l'image: {str(e)}"}), 500

@app.route('/api/images', methods=['GET'])
def get_all_images():
    images = ImageService.get_all_images()
    return jsonify([i.to_dict() for i in images])

@app.route('/api/images/<int:image_id>', methods=['DELETE'])
def delete_image(image_id):
    deleted = ImageService.delete_image(image_id, app.config['UPLOAD_FOLDER'])
    if not deleted:
        return jsonify({'message': 'Image non trouvée'}), 404
    return jsonify({'message': 'Image supprimée avec succès'}), 204

# --- Consumption Endpoints ---

@app.route('/api/consumptions', methods=['GET'])
def get_all_consumptions():
    consumptions = ConsumptionService.get_all_consumptions()
    return jsonify([c.to_dict() for c in consumptions])

@app.route('/api/consumptions/<int:consumption_id>', methods=['GET'])
def get_consumption_by_id(consumption_id):
    consumption = ConsumptionService.get_consumption_by_id(consumption_id)
    if consumption is None:
        return jsonify({'message': 'Consommation non trouvée'}), 404
    return jsonify(consumption.to_dict())

@app.route('/api/consumptions', methods=['POST'])
def create_consumption():
    data = request.get_json()
    new_consumption, error_message = ConsumptionService.create_consumption(data)
    if error_message:
        if "non trouvée" in error_message:
            return jsonify({'message': error_message}), 404
        return jsonify({'message': error_message}), 400
    return jsonify(new_consumption.to_dict()), 201

@app.route('/api/consumptions/<int:consumption_id>', methods=['PUT'])
def update_consumption(consumption_id):
    data = request.get_json()
    updated_consumption, error_message = ConsumptionService.update_consumption(consumption_id, data)
    if error_message:
        if "non trouvée" in error_message:
            return jsonify({'message': error_message}), 404
        return jsonify({'message': error_message}), 400
    if updated_consumption is None:
        return jsonify({'message': 'Consommation non trouvée'}), 404
    return jsonify(updated_consumption.to_dict())


@app.route('/api/consumptions/<int:consumption_id>', methods=['DELETE'])
def delete_consumption(consumption_id):
    deleted = ConsumptionService.delete_consumption(consumption_id)
    if not deleted:
        return jsonify({'message': 'Consommation non trouvée'}), 404
    return jsonify({'message': 'Consommation supprimée avec succès'}), 204

# --- Logique d'Allergie ---

@app.route('/api/personnes/<int:personne_id>/allergies/<int:food_id>', methods=['GET'])
def check_allergy(personne_id, food_id):
    response_data = ConsumptionService.check_allergy_to_food(personne_id, food_id)
    # Vérifie si le message du service indique une erreur 404 (Personne/Aliment non trouvé)
    if response_data.get('message') and ("non trouvée" in response_data['message']):
        return jsonify(response_data), 404
    return jsonify(response_data), 200 # Sinon, c'est un 200 OK
