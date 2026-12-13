"""add entity resolution tables

Revision ID: a1b2c3d4e5f6
Revises: 59e23fca76ac
Create Date: 2026-12-08 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = '59e23fca76ac'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create canonical_entities and entity_aliases tables."""
    op.create_table(
        'canonical_entities',
        sa.Column('canonical_id', sa.String(length=40), nullable=False),
        sa.Column('entity_type', sa.String(length=30), nullable=False),
        sa.Column('canonical_name', sa.String(length=150), nullable=False),
        sa.Column('source_table', sa.String(length=30), nullable=False),
        sa.Column('source_id', sa.String(length=40), nullable=False),
        sa.Column('city', sa.String(length=100), nullable=True),
        sa.Column('country', sa.String(length=100), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False, server_default='1.0'),
        sa.PrimaryKeyConstraint('canonical_id'),
    )
    op.create_index(op.f('ix_canonical_entities_canonical_name'), 'canonical_entities', ['canonical_name'], unique=False)
    op.create_index(op.f('ix_canonical_entities_entity_type'), 'canonical_entities', ['entity_type'], unique=False)
    op.create_index(op.f('ix_canonical_entities_source_id'), 'canonical_entities', ['source_id'], unique=False)

    op.create_table(
        'entity_aliases',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('canonical_id', sa.String(length=40), nullable=False),
        sa.Column('alias_name', sa.String(length=150), nullable=False),
        sa.Column('normalized_name', sa.String(length=150), nullable=False),
        sa.Column('source', sa.String(length=50), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False, server_default='1.0'),
        sa.ForeignKeyConstraint(['canonical_id'], ['canonical_entities.canonical_id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('canonical_id', 'normalized_name', name='uq_entity_alias'),
    )
    op.create_index(op.f('ix_entity_aliases_canonical_id'), 'entity_aliases', ['canonical_id'], unique=False)
    op.create_index(op.f('ix_entity_aliases_normalized_name'), 'entity_aliases', ['normalized_name'], unique=False)


def downgrade() -> None:
    """Drop entity resolution tables."""
    op.drop_index(op.f('ix_entity_aliases_normalized_name'), table_name='entity_aliases')
    op.drop_index(op.f('ix_entity_aliases_canonical_id'), table_name='entity_aliases')
    op.drop_table('entity_aliases')
    op.drop_index(op.f('ix_canonical_entities_source_id'), table_name='canonical_entities')
    op.drop_index(op.f('ix_canonical_entities_entity_type'), table_name='canonical_entities')
    op.drop_index(op.f('ix_canonical_entities_canonical_name'), table_name='canonical_entities')
    op.drop_table('canonical_entities')
