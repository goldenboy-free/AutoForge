"""add_contacts_table

Revision ID: 95c840cef6f8
Revises: 1b2f64a6a32f
Create Date: 2026-07-12 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '95c840cef6f8'
down_revision: Union[str, Sequence[str], None] = '1b2f64a6a32f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('leads', sa.Column('contact_discovered_at', sa.DateTime(timezone=True), nullable=True))

    op.create_table(
        'contacts',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('lead_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('linkedin_url', sa.String(length=500), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('source', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_contacts_lead_id', 'contacts', ['lead_id'], unique=False)
    op.create_index('ix_contacts_email', 'contacts', ['email'], unique=False)
    op.create_index('ix_contacts_linkedin_url', 'contacts', ['linkedin_url'], unique=False)

    # Partial unique indexes: a lead cannot have two contacts with the same
    # email/LinkedIn URL, but the same email/URL may appear under different leads.
    op.create_index(
        'ix_contacts_lead_email_unique',
        'contacts',
        ['lead_id', 'email'],
        unique=True,
        postgresql_where=sa.text('email IS NOT NULL'),
    )
    op.create_index(
        'ix_contacts_lead_linkedin_unique',
        'contacts',
        ['lead_id', 'linkedin_url'],
        unique=True,
        postgresql_where=sa.text('linkedin_url IS NOT NULL'),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_contacts_lead_linkedin_unique', table_name='contacts', postgresql_where=sa.text('linkedin_url IS NOT NULL'))
    op.drop_index('ix_contacts_lead_email_unique', table_name='contacts', postgresql_where=sa.text('email IS NOT NULL'))
    op.drop_index('ix_contacts_linkedin_url', table_name='contacts')
    op.drop_index('ix_contacts_email', table_name='contacts')
    op.drop_index('ix_contacts_lead_id', table_name='contacts')
    op.drop_table('contacts')
    op.drop_column('leads', 'contact_discovered_at')
