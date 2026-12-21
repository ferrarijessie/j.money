"""Add recurrent and end_date to saving_type

Revision ID: b7c4e1a92d10
Revises: 940f1d243748
Create Date: 2026-12-21 12:07:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b7c4e1a92d10'
down_revision = '940f1d243748'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('saving_type', schema=None) as batch_op:
        batch_op.add_column(sa.Column('recurrent', sa.Boolean(), nullable=True))
        batch_op.add_column(sa.Column('end_date', sa.Date(), nullable=True))


def downgrade():
    with op.batch_alter_table('saving_type', schema=None) as batch_op:
        batch_op.drop_column('end_date')
        batch_op.drop_column('recurrent')
