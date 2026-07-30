# Generateur_OS_API

API REST pour Generateur OS — application de gestion d'ordres de service.

## Stack

- Python 3.13+
- FastAPI
- SQLAlchemy 2.x
- PostgreSQL (production) / SQLite (d\u00e9veloppement)
- Alembic
- Pydantic v2
- Uvicorn

## Installation

```bash
# Cloner le d\u00e9p\u00f4t
git clone https://github.com/votre-compte/Generateur_OS_API.git
cd Generateur_OS_API

# Cr\u00e9er un environnement virtuel
python -m venv .venv

# Activer l'environnement
# Windows :
.venv\Scripts\activate
# Linux / macOS :
source .venv/bin/activate

# Installer les d\u00e9pendances
pip install -r requirements.txt

# Configurer les variables d'environnement
cp .env.example .env
# \u00c9diter .env avec vos param\u00e8tres (PostgreSQL ou SQLite)
```

## Configuration

### Avec PostgreSQL (production)

```bash
# \u00c9diter .env
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/generateur_os

# Cr\u00e9er la base de donn\u00e9es
psql -U postgres -c "CREATE DATABASE generateur_os;"
```

### Avec SQLite (d\u00e9veloppement rapide)

```bash
# \u00c9diter .env
DATABASE_URL=sqlite:///./app.db
```

## D\u00e9marrage

```bash
# Appliquer les migrations
alembic upgrade head

# Cr\u00e9er le compte admin
python scripts/seed.py

# Lancer le serveur de d\u00e9veloppement
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API est accessible sur [http://localhost:8000](http://localhost:8000).

Documentation interactive : [http://localhost:8000/docs](http://localhost:8000/docs)

## Tests

```bash
# Ex\u00e9cuter tous les tests
pytest tests/ -v

# Ex\u00e9cuter une cat\u00e9gorie sp\u00e9cifique
pytest tests/test_marches.py -v
pytest tests/test_ordres_service.py -v
pytest tests/test_auth.py -v
```

## Authentification

Seuls les endpoints `/api/auth/login` et `/api/health` sont publics.

Tous les autres endpoints n\u00e9cessitent un token JWT obtenu via :

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

Utiliser le token dans le header `Authorization: Bearer <token>`.

## R\u00f4les et permissions

| R\u00f4le | Permissions |
|-----------|-------------|
| Administrateur | CRUD complet (march\u00e9s, OS, utilisateurs, param\u00e8tres, logs) |
| Agent | CRUD complet (march\u00e9s, OS), lecture param\u00e8tres |
| Lecture seule | Lecture seule (march\u00e9s, OS, param\u00e8tres) |

## API

### Sant\u00e9

| M\u00e9thode | URL | Description |
|-----------|-----|-------------|
| GET | `/api/health` | Statut du service |

### Authentification

| M\u00e9thode | URL | Description |
|-----------|-----|-------------|
| POST | `/api/auth/login` | Connexion |
| POST | `/api/auth/refresh` | Rafra\u00eechir le token |
| POST | `/api/auth/logout` | D\u00e9connexion |
| GET | `/api/auth/me` | Profil utilisateur |

### March\u00e9s

| M\u00e9thode | URL | Description |
|-----------|-----|-------------|
| GET | `/api/marches` | Liste pagin\u00e9e avec recherche et tri |
| GET | `/api/marches/{id}` | D\u00e9tail d'un march\u00e9 |
| POST | `/api/marches` | Cr\u00e9er un march\u00e9 |
| PUT | `/api/marches/{id}` | Modifier un march\u00e9 |
| DELETE | `/api/marches/{id}` | Supprimer un march\u00e9 |

### Ordres de service

| M\u00e9thode | URL | Description |
|-----------|-----|-------------|
| GET | `/api/ordres-service` | Liste pagin\u00e9e avec recherche, filtres et tri |
| GET | `/api/ordres-service/stats` | Statistiques par type |
| GET | `/api/ordres-service/recent` | Derniers OS cr\u00e9\u00e9s |
| GET | `/api/ordres-service/{id}` | D\u00e9tail d'un OS |
| POST | `/api/ordres-service` | Cr\u00e9er un OS |
| PUT | `/api/ordres-service/{id}` | Modifier un OS |
| DELETE | `/api/ordres-service/{id}` | Supprimer un OS |

## Structure du projet

```
app/
├── api/           # Routeurs FastAPI
├── auth/          # Authentification JWT
├── core/          # Configuration, s\u00e9curit\u00e9
├── database/      # Base SQLAlchemy, session
├── models/        # Mod\u00e8les SQLAlchemy
├── schemas/       # Sch\u00e9mas Pydantic
├── services/      # Logique m\u00e9tier
├── repositories/  # Acc\u00e8s aux donn\u00e9es (CRUD)
├── utils/         # Utilitaires
└── main.py        # Point d'entr\u00e9e FastAPI

tests/             # Tests pytest
migrations/        # Migrations Alembic
scripts/           # Scripts utilitaires (seed)
```

## D\u00e9ploiement

### Render / Railway

1. Connecter le d\u00e9p\u00f4t GitHub
2. D\u00e9finir les variables d'environnement (voir `.env.example`)
3. Commande de d\u00e9marrage : `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Docker

```bash
docker build -t generateur-os-api .
docker run -p 8000:8000 generateur-os-api
```

---

**Auteur : CHABANE Omar** — Version 1.0.0
