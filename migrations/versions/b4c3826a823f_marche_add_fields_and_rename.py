"""marche_add_fields_and_rename

Revision ID: b4c3826a823f
Revises: b8fda15db7dc
Create Date: 2026-07-31 02:31:27.123068
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'b4c3826a823f'
down_revision: Union[str, None] = 'b8fda15db7dc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('marches', 'nom_societe', new_column_name='societe')
    op.alter_column('marches', 'nom_gerant', new_column_name='gerant')
    op.add_column('marches', sa.Column('directeur', sa.String(length=255), nullable=False, server_default=''))
    op.add_column('marches', sa.Column('date_creation', sa.String(length=50), nullable=False, server_default=''))
    if op.get_bind().dialect.name != "sqlite":
        op.alter_column('marches', 'directeur', server_default=None)
        op.alter_column('marches', 'date_creation', server_default=None)


def downgrade() -> None:
    op.drop_column('marches', 'date_creation')
    op.drop_column('marches', 'directeur')
    op.alter_column('marches', 'societe', new_column_name='nom_societe')
    op.alter_column('marches', 'gerant', new_column_name='nom_gerant')
