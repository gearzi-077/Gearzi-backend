"""add customer location to rental requests

Revision ID: 7c1d2e9f4a10
Revises: 3696f3ae52e4
Create Date: 2026-12-23

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '7c1d2e9f4a10'
down_revision: Union[str, Sequence[str], None] = '3696f3ae52e4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('rental_requests', sa.Column('customer_location', sa.String(length=300), nullable=True))
    op.add_column('rental_requests', sa.Column('customer_latitude', sa.Float(), nullable=True))
    op.add_column('rental_requests', sa.Column('customer_longitude', sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column('rental_requests', 'customer_longitude')
    op.drop_column('rental_requests', 'customer_latitude')
    op.drop_column('rental_requests', 'customer_location')
