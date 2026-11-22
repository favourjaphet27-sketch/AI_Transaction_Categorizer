"""allow manual status

Revision ID: 9da9c688396b
Revises: 5fcadd2bccf4
Create Date: 2026-10-25 08:06:07.627716

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "9da9c688396b"
down_revision: Union[str, Sequence[str], None] = "5fcadd2bccf4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.drop_constraint("ck_suggestion_status", "transaction_suggestions", type_="check")
    op.drop_constraint(
        "ck_suggestion_failed_has_no_suggestion",
        "transaction_suggestions",
        type_="check",
    )

    op.create_check_constraint(
        "ck_suggestion_status",
        "transaction_suggestions",
        "status IN ('pending', 'approved', 'corrected', 'ai_failed', 'manual')",
    )
    op.create_check_constraint(
        "ck_suggestion_failed_has_no_suggestion",
        "transaction_suggestions",
        "(status IN ('ai_failed', 'manual') AND suggested_category IS NULL) "
        "OR (status NOT IN ('ai_failed', 'manual') AND suggested_category IS NOT NULL)",
    )


def downgrade():
    op.drop_constraint("ck_suggestion_status", "transaction_suggestions", type_="check")
    op.drop_constraint(
        "ck_suggestion_failed_has_no_suggestion",
        "transaction_suggestions",
        type_="check",
    )

    op.create_check_constraint(
        "ck_suggestion_status",
        "transaction_suggestions",
        "status IN ('pending', 'approved', 'corrected', 'ai_failed')",
    )
    op.create_check_constraint(
        "ck_suggestion_failed_has_no_suggestion",
        "transaction_suggestions",
        "(status = 'ai_failed' AND suggested_category IS NULL) "
        "OR (status != 'ai_failed' AND suggested_category IS NOT NULL)",
    )
