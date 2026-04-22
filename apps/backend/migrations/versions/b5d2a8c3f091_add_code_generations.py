"""add code_generations table

Revision ID: b5d2a8c3f091
Revises: a3c9f1d2e845
Create Date: 2026-04-21 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'b5d2a8c3f091'
down_revision: Union[str, Sequence[str], None] = 'a3c9f1d2e845'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'code_generations',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('project_structure', sa.JSON(), nullable=True),
        sa.Column('setup_instructions', sa.Text(), nullable=True),
        sa.Column('next_steps', sa.JSON(), nullable=True),
        sa.Column('file_count', sa.Integer(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id']),
        sa.PrimaryKeyConstraint('id'),
    )


def downgrade() -> None:
    op.drop_table('code_generations')
