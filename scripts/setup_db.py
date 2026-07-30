#!/usr/bin/env python3
"""Cree la base de donnees PostgreSQL si elle n'existe pas, puis les tables."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.session import ensure_database_exists, init_tables


def main():
    ensure_database_exists()
    init_tables()
    print("Base de donnees prete.")


if __name__ == "__main__":
    main()
