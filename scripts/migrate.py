#!/usr/bin/env python3
"""Applique les migrations Alembic a la base de donnees."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)-5s | %(message)s")
logger = logging.getLogger("migrate")

from alembic.config import Config
from alembic import command


def main():
    logger.info("Application des migrations Alembic...")
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")
    logger.info("Migrations appliquees avec succes.")


if __name__ == "__main__":
    main()
