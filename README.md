Application de Gestion des Allergies (API Flask) - Code Source

Ce dossier contient le code source Python de l'application API de gestion des allergies développée avec Flask.
Rapport Complet du Projet
Rapport de Développement : Application de Gestion des Allergies (Flask)

Ce rapport vise à synthétiser le processus de développement de l'application API de gestion des allergies, en détaillant son architecture, les étapes clés, les défis rencontrés et les solutions mises en œuvre, afin de faciliter une compréhension claire du projet.
1. Introduction au Projet

L'objectif de cette application est de fournir une API RESTful pour gérer des informations liées aux allergies et aux consommations alimentaires. Elle permet de suivre les personnes, les aliments, les ingrédients, les consommations, et de déterminer la probabilité d'une réaction allergique d'une personne à un aliment donné.
2. Technologies Utilisées

    Backend Framework : Flask (Python)

    Base de Données : PostgreSQL

    ORM (Object-Relational Mapping) : Flask-SQLAlchemy

    Conteneurisation : Docker et Docker Compose

    Gestion des Dépendances Python : pip et requirements.txt

    Variables d'Environnement : python-dotenv

    Sérialisation/Désérialisation : jsonify (Flask), json (Python standard)

    Gestion des fichiers : os, shutil, werkzeug.utils.secure_filename

3. Architecture de l'Application

L'application est structurée de manière modulaire pour une meilleure organisation et maintenabilité :

    app.py : Le point d'entrée de l'application Flask. Il initialise l'application, la base de données (db), et configure les dossiers d'upload.

    config.py : Contient la configuration de l'application (URI de la base de données, clé secrète, dossier d'upload), chargée depuis un fichier .env.

    models.py : Définit la structure de la base de données en tant que modèles Python (Personne, Food, Ingredient, Image, Consumption). Il inclut également des méthodes to_dict() pour faciliter la sérialisation en JSON et les relations entre les entités (db.relationship, back_populates, db.ForeignKey).

    services.py : Introduit une couche de logique métier. Les opérations CRUD (Créer, Lire, Mettre à jour, Supprimer) et la logique spécifique (vérification des allergies) sont encapsulées dans des classes de service statiques. Cela sépare la logique métier des préoccupations de la route HTTP.

    routes.py : Définit les points d'API (endpoints). Chaque fonction de route gère une requête HTTP spécifique en interagissant avec les services appropriés et en retournant des réponses JSON.

    init_db.py : Un script d'initialisation crucial exécuté au démarrage du conteneur Flask. Il est responsable de la création des tables dans la base de données et du chargement des données par défaut si la base de données est vide.

    default_data.json : Contient un ensemble de données factices structurées en JSON pour pré-remplir la base de données au premier démarrage.

    uploads/ : Dossier pour le stockage des images téléchargées par les utilisateurs, qui contient également les images par défaut.

    Dockerfile et docker-compose.yml : Configurateur et orchestrateur Docker pour la construction de l'image de l'application Flask et le déploiement multi-conteneurs avec une base de données PostgreSQL.

4. Étapes Clés du Développement

Le développement de cette application a suivi une approche itérative, en résolvant des problèmes spécifiques à chaque étape :

    Initialisation du Projet Flask et Docker : Mise en place des fichiers de base (app.py, config.py, requirements.txt, Dockerfile, docker-compose.yml) pour obtenir un environnement de développement fonctionnel.

    Définition du Schéma de Base de Données (models.py) : Création des classes Python représentant les tables et leurs colonnes, y compris les clés primaires, les contraintes de nullité et les relations entre les tables (One-to-Many, Many-to-Many).

    Implémentation des Opérations CRUD de Base (routes.py) : Développement des premiers endpoints pour l'entité Personne (GET, POST, PUT, DELETE) pour valider la connexion à la base de données et la sérialisation JSON.

    Refactorisation avec une Couche de Services (services.py) : Introduction d'une couche de services pour séparer la logique métier (accès DB, calculs) de la couche de présentation (gestion des requêtes HTTP). Cela rend le code plus propre, plus modulaire et plus facile à tester.

    Gestion des Relations SQLAlchemy : Affinement des définitions de relations (db.relationship) en utilisant backref ou, plus explicitement, back_populates pour établir des liens bidirectionnels corrects entre les modèles (ex: Personne et Consumption, Food et Consumption, Food et Ingredient).

    Gestion des Fichiers (Images) : Implémentation des fonctionnalités d'upload et de téléchargement d'images, avec stockage sur le système de fichiers (uploads/) et enregistrement des métadonnées dans la base de données. Utilisation de werkzeug.utils.secure_filename pour sécuriser les noms de fichiers.

    Développement de la Logique Métier Spécifique (Vérification des Allergies) : Création d'un endpoint et d'une méthode de service pour calculer la probabilité d'une réaction allergique basée sur l'historique des consommations.

    Initialisation des Données par Défaut (init_db.py et default_data.json) : Mise en place d'un mécanisme pour charger des données de base dans la base de données au premier démarrage de l'application, facilitant le prototypage et les tests. La logique vérifie si la DB est vide avant de charger les données.

5. Défis Rencontrés et Solutions

Plusieurs défis ont été relevés et ont nécessité des itérations pour aboutir à une solution robuste :

    Erreurs de Relations SQLAlchemy (InvalidRequestError: property of that name exists on mapper) : Ce problème est survenu lorsque le backref d'une relation tentait de créer un attribut avec le même nom qu'un attribut déjà défini sur le modèle lié.

        Solution : Utilisation de back_populates de manière explicite et cohérente sur les deux côtés des relations bidirectionnelles (Personne.consumptions et Consumption.personne, Food.consumptions et Consumption.food).

    Problèmes de Timing Docker Compose (Connection refused, UndefinedTable) : L'application Flask tentait de se connecter à PostgreSQL ou d'interroger des tables avant que la base de données ne soit pleinement opérationnelle et que les tables ne soient créées.

        Solution : Implémentation d'une logique de retries (tentatives de reconnexion) dans init_db.py (wait_for_db function) pour attendre que la base de données soit accessible. De plus, db.create_all() a été déplacé pour s'exécuter avant toute tentative d'interrogation de la base de données.

    Strictness de datetime.fromisoformat() : Le format de date JSON avec un 'Z' final posait problème pour la conversion en objet datetime.

        Solution : Modification du format de date dans default_data.json de 'YYYY-MM-DDTHH:MM:SSZ' à 'YYYY-MM-DDTHH:MM:SS+00:00' pour être pleinement compatible avec datetime.fromisoformat().

    Correspondance des Données par Défaut : Assurer que les noms référencés dans default_data.json (notamment pour les liaisons personne_name et food_name dans les consommations) correspondaient exactement aux noms des entités créées.

        Solution : Utilisation de dictionnaires de mappage (personne_map, food_map) dans init_db.py pour stocker les objets fraîchement créés et les récupérer par leur nom pour établir les relations. Ajout de logs de débogage pour identifier les données manquantes.

    Gestion des Images par Défaut : S'assurer que les images physiques par défaut étaient au bon endroit (le volume uploads) et que leurs enregistrements DB étaient créés sans conflit.

        Solution : Le script init_db.py a été adapté pour vérifier l'existence des fichiers images dans le dossier uploads et créer uniquement les enregistrements en base de données si le fichier physique est présent et si l'enregistrement n'existe pas déjà.

6. Instructions pour Exécuter et Tester le Code

Cette application est conteneurisée à l'aide de Docker Compose.

Pré-requis :

    Docker Desktop (incluant Docker Engine et Docker Compose) installé sur votre machine.

Étapes de Démarrage :

    Naviguer vers le dossier de l'application :
    Ouvrez un terminal et naviguez jusqu'à la racine du projet Flask (le dossier Python_Docker_Image qui contient Dockerfile, docker-compose.yml, etc.).

        Note : Pour la soumission, ce dossier sera Prenom_Matricule/Python_Docker_Image/.

    Lancer les conteneurs Docker Compose :
    Exécutez la commande suivante. Elle construira l'image Docker de votre application Flask et démarrera l'application ainsi qu'une base de données PostgreSQL. Le paramètre --volumes --rmi all est essentiel pour un premier démarrage ou pour réinitialiser complètement la base de données et charger les données par défaut.

    docker compose down --volumes --rmi all # Supprime toutes les données et images Docker précédentes
    docker compose build --no-cache         # Reconstruit l'image de l'application (important après des modifications de code)
    docker compose up -d                    # Démarre les services en arrière-plan

    Vérifier le démarrage (Optionnel mais Recommandé) :
    Vous pouvez surveiller les logs de l'application pour confirmer que tout a démarré correctement et que les données par défaut ont été chargées :

    docker compose logs app

    Recherchez des messages tels que "Connexion à la base de données réussie", "Tables de base de données créées ou déjà existantes.", et "Chargement des données par défaut TERMINÉ.".

L'API sera accessible sur http://localhost:8080/.
Instructions de Test de l'API :

Utilisez un outil comme Postman, Insomnia ou curl pour interagir avec l'API.
Tests de Vérification des Données par Défaut (GET)

    Page d'accueil : GET http://localhost:8080/

        Réponse attendue : "Bienvenue sur l'API AllergieApp (Flask) !"

    Récupérer toutes les Personnes : GET http://localhost:8080/api/personnes

        Attendu : Une liste JSON des personnes par défaut.

    Récupérer tous les Ingrédients : GET http://localhost:8080/api/ingredients

        Attendu : Une liste JSON des ingrédients par défaut.

    Récupérer tous les Aliments : GET http://localhost:8080/api/foods

        Attendu : Une liste JSON des aliments par défaut avec leurs ingrédients.

    Récupérer toutes les Consommations : GET http://localhost:8080/api/consumptions

        Attendu : Une liste JSON des consommations par défaut.

    Récupérer toutes les Images (enregistrements DB) : GET http://localhost:8080/api/images

        Attendu : Une liste JSON des enregistrements d'images par défaut.

    Télécharger une Image : GET http://localhost:8080/api/images/download/gateau.jpeg (ou un autre nom de fichier comme eru3.jpeg)

        Attendu : L'image devrait être téléchargée ou affichée.

Tests CRUD (Exemples)

    Créer une Personne : POST http://localhost:8080/api/personnes

        Body (JSON) : {"name": "Test User", "age": 40, "description": "A new user."}

        Attendu : Statut 201 Created avec les détails de la nouvelle personne.

    Mettre à jour un Aliment : PUT http://localhost:8080/api/foods/1 (remplacez 1 par un ID existant)

        Body (JSON) : {"description": "Updated description for food."}

        Attendu : Statut 200 OK avec la description mise à jour.

    Supprimer une Personne : DELETE http://localhost:8080/api/personnes/5 (remplacez 5 par un ID existant)

        Attendu : Statut 204 No Content.

Tests de Logique d'Allergie

    Vérifier l'allergie de Mael à "eru" (forte probabilité avec données par défaut) :

        GET http://localhost:8080/api/personnes/1/allergies/4 (Vérifiez les IDs corrects avec les requêtes GET précédentes)

        Attendu : Statut 200 OK, {"isAllergic": true, ...}

    Vérifier l'allergie (Personne ou Aliment non existant) :

        GET http://localhost:8080/api/personnes/999/allergies/1

        Attendu : Statut 404 Not Found.


