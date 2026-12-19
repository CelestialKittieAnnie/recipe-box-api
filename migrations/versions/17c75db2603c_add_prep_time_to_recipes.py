"""add prep_time to recipes

Revision ID: 17c75db2603c
Revises: eaf44c52ad9a
Create Date: 2026-12-19 15:52:38.841325

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '17c75db2603c'
down_revision = 'eaf44c52ad9a'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('recipes', sa.Column('prep_time', sa.Integer(), nullable=True))


def downgrade():
    op.drop_column('recipes', 'prep_time')
