#!/usr/bin/env python3
"""Cree le compte admin initial dans la base de donnees."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.session import SessionLocal
from app.models.user import User
from app.core.security import hash_password
from app.core.constants import Role


def seed():
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == "admin").first()
        if existing:
            print("L'utilisateur admin existe deja.")
            return

        admin = User(
            username="admin",
            hashed_password=hash_password("admin123"),
            full_name="Administrateur",
            email="admin@generateur-os.local",
            role=Role.ADMIN.value,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print("Admin cree : admin / admin123 (role: Administrateur)")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
