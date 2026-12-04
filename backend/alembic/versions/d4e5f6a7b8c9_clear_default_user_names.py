"""clear default user names

Имя в профиле задаёт сам пользователь. Раньше при первом входе FastAPI
подставлял в него логин, если authentik не присылал name. Чистим такие
сгенерированные значения: у них имя в точности совпадает с логином.

Revision ID: d4e5f6a7b8c9
Revises: c8d2e3f4a5b6
Create Date: 2026-12-04 15:05:00.000000

"""

from typing import Sequence, Union

from alembic import op

revision: str = "d4e5f6a7b8c9"
down_revision: Union[str, Sequence[str], None] = "c8d2e3f4a5b6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("UPDATE users SET name = '' WHERE btrim(name) = btrim(username)")


def downgrade() -> None:
    # Восстановить сгенерированные имена нельзя — они были копией логина.
    pass
