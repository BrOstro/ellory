"""add implementation_plans and code_reviews tables

Revision ID: c7e4b1d9a302
Revises: b5d2a8c3f091
Create Date: 2026-04-21 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'c7e4b1d9a302'
down_revision: Union[str, Sequence[str], None] = 'b5d2a8c3f091'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'implementation_plans',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('phases', sa.JSON(), nullable=True),
        sa.Column('total_files_estimate', sa.Integer(), nullable=True),
        sa.Column('setup_instructions', sa.Text(), nullable=True),
        sa.Column('next_steps', sa.JSON(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id']),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'code_reviews',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('approved', sa.Boolean(), nullable=True),
        sa.Column('issues', sa.JSON(), nullable=True),
        sa.Column('suggestions', sa.JSON(), nullable=True),
        sa.Column('overall_score', sa.Integer(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id']),
        sa.PrimaryKeyConstraint('id'),
    )


def downgrade() -> None:
    op.drop_table('code_reviews')
    op.drop_table('implementation_plans')
