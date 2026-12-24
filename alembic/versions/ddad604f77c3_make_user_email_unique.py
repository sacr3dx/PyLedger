"""Make category names unique per user.

Revision ID: ddad604f77c3
Revises: d10fe5176ef6
Create Date: 2026-12-12 18:53:42.757633

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = 'ddad604f77c3'
down_revision: Union[str, Sequence[str], None] = 'd10fe5176ef6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_categories_user_id_name", "categories", ["user_id", "name"]
    )


def downgrade() -> None:
    op.drop_constraint("uq_categories_user_id_name", "categories", type_="unique")
