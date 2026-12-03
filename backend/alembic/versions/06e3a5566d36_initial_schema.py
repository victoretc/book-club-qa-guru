"""initial schema

Revision ID: 06e3a5566d36
Revises:
Create Date: 2026-12-03 17:49:52.100774

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "06e3a5566d36"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_categories")),
    )
    op.create_index(op.f("ix_categories_slug"), "categories", ["slug"], unique=True)

    op.create_table(
        "clubs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("slug", sa.String(length=200), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("club_type", sa.String(length=50), nullable=False),
        sa.Column("book_title", sa.String(length=200), nullable=False),
        sa.Column("book_authors", sa.String(length=300), nullable=False),
        sa.Column("book_title_key", sa.String(length=400), nullable=False),
        sa.Column("book_authors_key", sa.String(length=400), nullable=False),
        sa.Column("publication_year", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("telegram_chat_link", sa.Text(), nullable=True),
        sa.Column("members_count", sa.Integer(), nullable=False),
        sa.Column("member_names", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_clubs")),
        sa.UniqueConstraint(
            "book_title_key",
            "book_authors_key",
            name="uq_clubs_book",
        ),
    )
    op.create_index(op.f("ix_clubs_book_title_key"), "clubs", ["book_title_key"], unique=False)
    op.create_index(op.f("ix_clubs_slug"), "clubs", ["slug"], unique=True)
    op.create_index(op.f("ix_clubs_title"), "clubs", ["title"], unique=False)

    op.create_table(
        "club_categories",
        sa.Column("club_id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["categories.id"],
            name=op.f("fk_club_categories_category_id_categories"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["club_id"],
            ["clubs.id"],
            name=op.f("fk_club_categories_club_id_clubs"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("club_id", "category_id", name=op.f("pk_club_categories")),
    )
    op.create_index(
        op.f("ix_club_categories_category_id"),
        "club_categories",
        ["category_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_club_categories_category_id"), table_name="club_categories")
    op.drop_table("club_categories")
    op.drop_index(op.f("ix_clubs_title"), table_name="clubs")
    op.drop_index(op.f("ix_clubs_slug"), table_name="clubs")
    op.drop_index(op.f("ix_clubs_book_title_key"), table_name="clubs")
    op.drop_table("clubs")
    op.drop_index(op.f("ix_categories_slug"), table_name="categories")
    op.drop_table("categories")
