"""add full_stack_strategies table

Revision ID: a3c9f1d2e845
Revises: e187f5b0e16d
Create Date: 2026-04-21 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'a3c9f1d2e845'
down_revision: Union[str, Sequence[str], None] = 'e187f5b0e16d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'full_stack_strategies',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('frontend', sa.Text(), nullable=True),
        sa.Column('backend', sa.Text(), nullable=True),
        sa.Column('database', sa.Text(), nullable=True),
        sa.Column('reasoning', sa.Text(), nullable=True),
        sa.Column('key_advantages', sa.JSON(), nullable=True),
        sa.Column('potential_drawbacks', sa.JSON(), nullable=True),
        sa.Column('recommended_for_this_project', sa.Text(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id']),
        sa.PrimaryKeyConstraint('id'),
    )


def downgrade() -> None:
    op.drop_table('full_stack_strategies')
