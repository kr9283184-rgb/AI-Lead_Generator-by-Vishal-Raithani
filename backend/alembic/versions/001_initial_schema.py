"""Create initial schema

Revision ID: 001
Revises:
Create Date: 2026-06-02
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "leads",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("business_name", sa.String(255), nullable=False, index=True),
        sa.Column("industry", sa.String(100), nullable=False, index=True),
        sa.Column("country", sa.String(100), nullable=True, index=True),
        sa.Column("city", sa.String(100), nullable=True, index=True),
        sa.Column("website", sa.String(500), nullable=True),
        sa.Column("website_status", sa.String(50), nullable=True, default="pending"),
        sa.Column("website_score", sa.Integer, nullable=True),
        sa.Column("opportunity_score", sa.Integer, nullable=True),
        sa.Column("public_email", sa.String(255), nullable=True),
        sa.Column("public_phone", sa.String(100), nullable=True),
        sa.Column("social_links", postgresql.JSONB, nullable=True, server_default=sa.text("'{}'::jsonb")),
        sa.Column("google_business_url", sa.String(500), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("status", sa.String(50), nullable=False, default="new"),
        sa.Column("source", sa.String(50), nullable=False, default="manual"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "website_audits",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("lead_id", postgresql.UUID(as_uuid=False), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("website_exists", sa.Boolean, default=False),
        sa.Column("ssl_valid", sa.Boolean, default=False),
        sa.Column("mobile_responsive", sa.Boolean, default=False),
        sa.Column("loading_speed_score", sa.Integer, default=0),
        sa.Column("modern_ui_score", sa.Integer, default=0),
        sa.Column("seo_score", sa.Integer, default=0),
        sa.Column("has_contact_form", sa.Boolean, default=False),
        sa.Column("has_booking_system", sa.Boolean, default=False),
        sa.Column("has_whatsapp", sa.Boolean, default=False),
        sa.Column("has_chatbot", sa.Boolean, default=False),
        sa.Column("has_online_ordering", sa.Boolean, default=False),
        sa.Column("broken_links_count", sa.Integer, default=0),
        sa.Column("accessibility_score", sa.Integer, default=0),
        sa.Column("health_score", sa.Integer, default=0),
        sa.Column("modernity_score", sa.Integer, default=0),
        sa.Column("conversion_score", sa.Integer, default=0),
        sa.Column("recommendations", postgresql.JSONB, nullable=True, server_default=sa.text("'[]'::jsonb")),
        sa.Column("raw_page_title", sa.String(500), nullable=True),
        sa.Column("raw_meta_description", sa.Text, nullable=True),
        sa.Column("ai_report", sa.Text, nullable=True),
        sa.Column("audited_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "outreach_messages",
        sa.Column("id", postgresql.UUID(as_uuid=False), primary_key=True),
        sa.Column("lead_id", postgresql.UUID(as_uuid=False), sa.ForeignKey("leads.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("proposal_type", sa.String(50), nullable=False),
        sa.Column("message_content", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("outreach_messages")
    op.drop_table("website_audits")
    op.drop_table("leads")
