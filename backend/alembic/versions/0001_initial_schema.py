"""initial schema — 11 tables

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

UUID = postgresql.UUID(as_uuid=True)
JSONB = postgresql.JSONB
NOW = sa.text("now()")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255)),
        sa.Column("city", sa.String(120)),
        sa.Column("state", sa.String(120)),
        sa.Column("role", sa.String(32), nullable=False, server_default="user"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_city", "users", ["city"])

    op.create_table(
        "cars",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("brand", sa.String(120), nullable=False),
        sa.Column("model", sa.String(120), nullable=False),
        sa.Column("body_type", sa.String(60), nullable=False),
        sa.Column("fuel", sa.String(40), nullable=False),
        sa.Column("transmission", sa.String(40), nullable=False),
        sa.Column("safety_rating", sa.Integer, nullable=False, server_default="0"),
        sa.Column("base_price", sa.Numeric(14, 2), nullable=False),
        sa.Column("mileage", sa.Numeric(8, 2), nullable=False),
        sa.Column("seats", sa.Integer, nullable=False, server_default="5"),
        sa.Column("resale_value", sa.Numeric(5, 2)),
        sa.Column("features", JSONB),
        sa.Column("dimensions", JSONB),
        sa.Column("available_cities", JSONB),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index("ix_cars_brand", "cars", ["brand"])
    op.create_index("ix_cars_model", "cars", ["model"])
    op.create_index("ix_cars_body_type", "cars", ["body_type"])
    op.create_index("ix_cars_fuel", "cars", ["fuel"])
    op.create_index("ix_cars_base_price", "cars", ["base_price"])
    op.create_index("ix_cars_brand_body_fuel", "cars", ["brand", "body_type", "fuel"])

    op.create_table(
        "car_variants",
        sa.Column("id", UUID, primary_key=True),
        sa.Column(
            "car_id", UUID, sa.ForeignKey("cars.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("price", sa.Numeric(14, 2), nullable=False),
        sa.Column("tier", sa.String(40), nullable=False),
        sa.Column("feature_diff", JSONB),
    )
    op.create_index("ix_car_variants_car_id", "car_variants", ["car_id"])

    op.create_table(
        "reviews",
        sa.Column("id", UUID, primary_key=True),
        sa.Column(
            "car_id", UUID, sa.ForeignKey("cars.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("rating", sa.Integer, nullable=False),
        sa.Column("body", sa.Text, nullable=False),
        sa.Column("source", sa.String(120)),
        sa.Column("review_date", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_reviews_car_id", "reviews", ["car_id"])

    op.create_table(
        "ownership_cost",
        sa.Column("id", UUID, primary_key=True),
        sa.Column(
            "car_id", UUID, sa.ForeignKey("cars.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column(
            "variant_id", UUID, sa.ForeignKey("car_variants.id", ondelete="CASCADE")
        ),
        sa.Column("fuel_cost", sa.Numeric(14, 2), nullable=False, server_default="0"),
        sa.Column("insurance", sa.Numeric(14, 2), nullable=False, server_default="0"),
        sa.Column("maintenance", sa.Numeric(14, 2), nullable=False, server_default="0"),
        sa.Column("service", sa.Numeric(14, 2), nullable=False, server_default="0"),
        sa.Column(
            "depreciation", sa.Numeric(14, 2), nullable=False, server_default="0"
        ),
        sa.Column(
            "five_year_total", sa.Numeric(14, 2), nullable=False, server_default="0"
        ),
        sa.Column(
            "annual_running_km", sa.Integer, nullable=False, server_default="12000"
        ),
    )
    op.create_index("ix_ownership_cost_car_id", "ownership_cost", ["car_id"])

    op.create_table(
        "buyer_profiles",
        sa.Column("id", UUID, primary_key=True),
        sa.Column(
            "user_id",
            UUID,
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("traits", JSONB),
        sa.Column("preferences", JSONB),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index("ix_buyer_profiles_user_id", "buyer_profiles", ["user_id"])

    op.create_table(
        "user_sessions",
        sa.Column("id", UUID, primary_key=True),
        sa.Column(
            "user_id",
            UUID,
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("refresh_token_hash", sa.String(255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index("ix_user_sessions_user_id", "user_sessions", ["user_id"])
    op.create_index(
        "ix_user_sessions_refresh_token_hash", "user_sessions", ["refresh_token_hash"]
    )

    op.create_table(
        "recommendations",
        sa.Column("id", UUID, primary_key=True),
        sa.Column(
            "buyer_profile_id",
            UUID,
            sa.ForeignKey("buyer_profiles.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "car_id", UUID, sa.ForeignKey("cars.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("match_score", sa.Integer, nullable=False),
        sa.Column("reasons", JSONB),
        sa.Column("pros", JSONB),
        sa.Column("cons", JSONB),
        sa.Column("expected_ownership_cost", sa.Numeric(14, 2)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index(
        "ix_recommendations_buyer_profile_id", "recommendations", ["buyer_profile_id"]
    )
    op.create_index("ix_recommendations_car_id", "recommendations", ["car_id"])

    op.create_table(
        "conversation_history",
        sa.Column("id", UUID, primary_key=True),
        sa.Column(
            "session_id",
            UUID,
            sa.ForeignKey("user_sessions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("user_id", UUID, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("message", sa.Text, nullable=False),
        sa.Column("intent", sa.String(60)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index(
        "ix_conversation_history_session_id", "conversation_history", ["session_id"]
    )
    op.create_index(
        "ix_conversation_history_user_id", "conversation_history", ["user_id"]
    )

    op.create_table(
        "comparison_history",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("user_id", UUID, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("car_ids", JSONB),
        sa.Column("verdict", sa.Text),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index("ix_comparison_history_user_id", "comparison_history", ["user_id"])

    op.create_table(
        "audit_logs",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("user_id", UUID, sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("action", sa.String(120), nullable=False),
        sa.Column("metadata", JSONB),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=NOW, nullable=False
        ),
    )
    op.create_index("ix_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"])


def downgrade() -> None:
    for table in [
        "audit_logs",
        "comparison_history",
        "conversation_history",
        "recommendations",
        "user_sessions",
        "buyer_profiles",
        "ownership_cost",
        "reviews",
        "car_variants",
        "cars",
        "users",
    ]:
        op.drop_table(table)
