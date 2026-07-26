import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.infrastructure.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class WorkspaceModel(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "workspaces"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    owner: Mapped["UserModel"] = relationship(
        back_populates="owned_workspaces",
        foreign_keys=[owner_id],
    )
    projects: Mapped[list["ProjectModel"]] = relationship(
        back_populates="workspace",
        cascade="all, delete-orphan",
    )
    members: Mapped[list["WorkspaceMemberModel"]] = relationship(
        back_populates="workspace",
        cascade="all, delete-orphan",
    )
