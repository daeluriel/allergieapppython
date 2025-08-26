# allergieapp_flask/models.py

from app import db
from datetime import datetime

# Modèle Personne
class Personne(db.Model):
    __tablename__ = 'personnes'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    description = db.Column(db.Text)

    # Relation One-to-Many avec Consumption
    # 'back_populates' indique que cette relation est la "face" opposée de l'attribut 'personne' dans le modèle Consumption.
    consumptions = db.relationship('Consumption', back_populates='personne', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Personne {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'description': self.description
        }

# Table de liaison pour les relations Many-to-Many entre Food et Ingredient
food_ingredients = db.Table('food_ingredients',
    db.Column('food_id', db.Integer, db.ForeignKey('foods.id'), primary_key=True),
    db.Column('ingredient_id', db.Integer, db.ForeignKey('ingredients.id'), primary_key=True)
)

# Modèle Ingredient
class Ingredient(db.Model):
    __tablename__ = 'ingredients'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)

    def __repr__(self):
        return f'<Ingredient {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description
        }

# Modèle Food
class Food(db.Model):
    __tablename__ = 'foods'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

    # Relation Many-to-Many avec Ingredient via la table de liaison
    ingredients = db.relationship('Ingredient', secondary=food_ingredients,
                                  lazy='subquery', backref=db.backref('foods', lazy=True))

    # Relation One-to-Many avec Image
    images = db.relationship('Image', backref='food', lazy=True, cascade="all, delete-orphan")

    # Relation One-to-Many avec Consumption
    # Note: 'back_populates' ici correspond à l'attribut 'food' dans le modèle Consumption
    consumptions = db.relationship('Consumption', back_populates='food', lazy=True, cascade="all, delete-orphan")


    def __repr__(self):
        return f'<Food {self.name}>'

    def to_dict(self, include_ingredients=False, include_images=False):
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description
        }
        if include_ingredients:
            data['ingredients'] = [ingredient.to_dict() for ingredient in self.ingredients]
        if include_images:
            data['images'] = [image.to_dict() for image in self.images]
        return data


# Modèle Image
class Image(db.Model):
    __tablename__ = 'images'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False) # Nom du fichier sur le disque
    url = db.Column(db.String(255), nullable=False)  # Chemin d'accès ou URL pour le frontend
    description = db.Column(db.Text)
    food_id = db.Column(db.Integer, db.ForeignKey('foods.id'), nullable=True) # Peut être None si l'image n'est pas liée à un aliment

    def __repr__(self):
        return f'<Image {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'url': self.url,
            'description': self.description,
            'food_id': self.food_id
        }

# Modèle Consumption
class Consumption(db.Model):
    __tablename__ = 'consumptions'
    id = db.Column(db.Integer, primary_key=True)
    consumption_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    allergic_reaction = db.Column(db.Boolean, nullable=False)
    reaction_description = db.Column(db.Text)

    personne_id = db.Column(db.Integer, db.ForeignKey('personnes.id'), nullable=False)
    food_id = db.Column(db.Integer, db.ForeignKey('foods.id'), nullable=False)

    # Relations pour accéder directement aux objets Personne et Food
    # 'back_populates' dans les deux sens pour une relation bidirectionnelle correcte
    personne = db.relationship('Personne', back_populates='consumptions', lazy='joined')
    food = db.relationship('Food', back_populates='consumptions', lazy='joined')


    def __repr__(self):
        return f'<Consumption {self.id} - Personne {self.personne_id} - Food {self.food_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'consumption_date': self.consumption_date.isoformat() if self.consumption_date else None,
            'allergic_reaction': self.allergic_reaction,
            'reaction_description': self.reaction_description,
            'personne': {
                'id': self.personne.id,
                'name': self.personne.name
            } if self.personne else None,
            'food': {
                'id': self.food.id,
                'name': self.food.name
            } if self.food else None
        }
