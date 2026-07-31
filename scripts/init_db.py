#!/usr/bin/env python3
"""Cree la base de donnees PostgreSQL si elle n'existe pas.

N'initialise PAS les tables (celles-ci sont creees par scripts/migrate.py).

Compatible Neon : si l'URL contient .neon.tech, seule la connexion
est testee (Neon ne permet pas de creer une base via SQL).
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)-5s | %(message)s")
logger = logging.getLogger("init_db")

from app.core.config import settings
from app.database.session import ensure_database_exists, check_database_connection, engine
from sqlalchemy import text


def _test_connection():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        logger.error("Echec de connexion a la base : %s", exc)
        return False


def main():
    logger.info("=== Initialisation de la base de donnees ===")
    safe_url = settings.DATABASE_URL
    if "@" in safe_url:
        safe_url = "***:***@" + safe_url.split("@", 1)[1]
    logger.info("URL cible : %s", safe_url)

    if "postgresql" not in settings.DATABASE_URL:
        logger.info("Base non PostgreSQL (SQLite) : aucune creation de base necessaire.")
        logger.info("=== Initialisation terminee ===")
        return

    is_neon = ".neon.tech" in settings.DATABASE_URL

    if is_neon:
        logger.info("Base hebergee sur Neon. Test de la connexion...")
        if _test_connection():
            logger.info("Connexion reussie.")
        else:
            logger.error("Impossible de se connecter a la base.")
            sys.exit(1)
    else:
        logger.info("Verification de la connexion PostgreSQL...")
        ensure_database_exists()

    logger.info("=== Initialisation terminee ===")
    logger.info("Prochaine etape : python scripts/migrate.py")


if __name__ == "__main__":
    main()
