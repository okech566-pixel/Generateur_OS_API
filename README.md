# Generateur_OS_API

API REST pour Generateur OS — application de gestion d'ordres de service.

## Stack

- Python 3.13+
- FastAPI
- SQLAlchemy 2.x
- PostgreSQL (Neon compatible)
- Alembic (migrations versionnées)
- Pydantic v2
- Uvicorn

## Installation

```bash
# Cloner le dépôt
git clone https://github.com/votre-compte/Generateur_OS_API.git
cd Generateur_OS_API

# Créer un environnement virtuel
python -m venv .venv

# Activer l'environnement
# Windows :
.venv\Scripts\activate
# Linux / macOS :
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# Éditer .env avec vos paramètres PostgreSQL (Neon)
```

## Configuration

### Avec PostgreSQL (production — Neon)

```bash
# Éditer .env
DATABASE_URL=postgresql+psycopg://user:password@ep-example-123456.eu-west-2.aws.neon.tech/generateur_os
```

### Avec SQLite (développement rapide)

```bash
# Éditer .env
DATABASE_URL=sqlite:///./app.db
```

## Démarrage (production)

```bash
# 1. Initialiser la base de données (création + tables)
python scripts/init_db.py

# 2. Appliquer les migrations versionnées
python scripts/migrate.py

# 3. Créer le compte administrateur
python scripts/seed.py

# 4. Lancer le serveur
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API est accessible sur [http://localhost:8000](http://localhost:8000).

Documentation interactive : [http://localhost:8000/docs](http://localhost:8000/docs)

## Scripts

| Script | Rôle |
|--------|------|
| `scripts/init_db.py` | Vérifie/crée la base PostgreSQL, initialise les tables |
| `scripts/migrate.py` | Applique les migrations Alembic (`alembic upgrade head`) |
| `scripts/seed.py` | Crée le compte admin (`admin / admin123`) |

## Tests

```bash
# Exécuter tous les tests
pytest tests/ -v

# Exécuter une catégorie spécifique
pytest tests/test_marches.py -v
pytest tests/test_ordres_service.py -v
pytest tests/test_auth.py -v
```

## Authentification

Seuls les endpoints `/api/auth/login` et `/api/health` sont publics.

Tous les autres endpoints nécessitent un token JWT obtenu via :

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

Utiliser le token dans le header `Authorization: Bearer <token>`.

## Rôles et permissions

| Rôle | Permissions |
|-----------|-------------|
| Administrateur | CRUD complet (marchés, OS, utilisateurs, paramètres, logs) |
| Agent | CRUD complet (marchés, OS), lecture paramètres |
| Lecture seule | Lecture seule (marchés, OS, paramètres) |

## API

### Santé

| Méthode | URL | Description |
|-----------|-----|-------------|
| GET | `/api/health` | Statut du service |

### Authentification

| Méthode | URL | Description |
|-----------|-----|-------------|
| POST | `/api/auth/login` | Connexion |
| POST | `/api/auth/refresh` | Rafraîchir le token |
| POST | `/api/auth/logout` | Déconnexion |
| GET | `/api/auth/me` | Profil utilisateur |

### Marchés

| Méthode | URL | Description |
|-----------|-----|-------------|
| GET | `/api/marches` | Liste paginée avec recherche et tri |
| GET | `/api/marches/{id}` | Détail d'un marché |
| POST | `/api/marches` | Créer un marché |
| PUT | `/api/marches/{id}` | Modifier un marché |
| DELETE | `/api/marches/{id}` | Supprimer un marché |

### Ordres de service

| Méthode | URL | Description |
|-----------|-----|-------------|
| GET | `/api/ordres-service` | Liste paginée avec recherche, filtres et tri |
| GET | `/api/ordres-service/stats` | Statistiques par type |
| GET | `/api/ordres-service/recent` | Derniers OS créés |
| GET | `/api/ordres-service/{id}` | Détail d'un OS |
| POST | `/api/ordres-service` | Créer un OS |
| PUT | `/api/ordres-service/{id}` | Modifier un OS |
| DELETE | `/api/ordres-service/{id}` | Supprimer un OS |

## Structure du projet

```
app/
├── api/           # Routeurs FastAPI
├── auth/          # Authentification JWT
├── core/          # Configuration, sécurité
├── database/      # Base SQLAlchemy, session
├── models/        # Modèles SQLAlchemy
├── schemas/       # Schémas Pydantic
├── services/      # Logique métier
├── repositories/  # Accès aux données (CRUD)
├── utils/         # Utilitaires
└── main.py        # Point d'entrée FastAPI

migrations/        # Migrations Alembic
scripts/           # Scripts d'initialisation
tests/             # Tests pytest
```

## Déploiement

### Render

1. Connecter le dépôt GitHub
2. Définir les variables d'environnement (voir `.env.example`)
3. Commande de démarrage : `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Docker

```bash
docker build -t generateur-os-api .
docker run -p 8000:8000 generateur-os-api
```

---

**Auteur : CHABANE Omar** — Version 1.0.0
