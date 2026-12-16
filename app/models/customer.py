from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Customer(Base):
    """
    Represents a customer account and its profile.
    """

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    loyalty_level: Mapped[str] = mapped_column(
        String(50),
        default="Silver",
        nullable=False,
    )

    bonus_points: Mapped[int] = mapped_column(
        default=0,
        nullable=False,
    )
