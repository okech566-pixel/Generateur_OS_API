#!/usr/bin/env python3
"""Cree une migration Alembic automatique."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alembic.config import Config
from alembic import command

alembic_cfg = Config(os.path.join(os.path.dirname(os.path.dirname(__file__)), "migrations", "alembic.ini"))
alembic_cfg.set_main_option("script_location", os.path.join(os.path.dirname(os.path.dirname(__file__)), "migrations"))

msg = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "auto migration"
command.revision(alembic_cfg, message=msg, autogenerate=True)
print(f"Migration creee : {msg}")
