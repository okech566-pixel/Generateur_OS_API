#!/usr/bin/env python3
"""Cree le compte administrateur initial dans la base de donnees."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)-5s | %(message)s")
logger = logging.getLogger("seed")

from app.database.session import SessionLocal
from app.models.user import User
from app.core.security import hash_password
from app.core.constants import Role


def seed():
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == "admin").first()
        if existing:
            logger.info("L'administrateur existe deja (username=admin).")
            return

        admin = User(
            username="admin",
            hashed_password=hash_password("admin123"),
            full_name="Administrateur",
            email="admin@localhost",
            role=Role.ADMIN.value,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        logger.info("Compte administrateur cree : admin / admin123")
    except Exception as exc:
        logger.error("Erreur lors de la creation de l'admin : %s", exc)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
