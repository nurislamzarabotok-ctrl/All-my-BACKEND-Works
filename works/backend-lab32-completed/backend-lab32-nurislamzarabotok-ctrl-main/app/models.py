from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    display_name: Mapped[str]
    role: Mapped[str] = mapped_column(server_default="user")
    password_hash: Mapped[str]
    bio: Mapped[str | None]
    avatar: Mapped[str | None]

    lots: Mapped[list["Lot"]] = relationship(back_populates="owner_user")
    bids: Mapped[list["Bid"]] = relationship(back_populates="author_user")

    @property
    def avatar_url(self) -> str | None:
        return f"/users/{self.id}/avatar" if self.avatar else None


class Lot(Base):
    __tablename__ = "lots"
    __table_args__ = (CheckConstraint("start_price > 0", name="lot_start_price_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    start_price: Mapped[int]
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    owner_user: Mapped["User"] = relationship(back_populates="lots")
    bids: Mapped[list["Bid"]] = relationship(
        back_populates="lot", cascade="all, delete-orphan"
    )

    @property
    def owner(self) -> str:
        return self.owner_user.name


class Bid(Base):
    __tablename__ = "bids"
    __table_args__ = (CheckConstraint("amount > 0", name="bid_amount_positive"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    lot_id: Mapped[int] = mapped_column(ForeignKey("lots.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    amount: Mapped[int]

    lot: Mapped["Lot"] = relationship(back_populates="bids")
    author_user: Mapped["User"] = relationship(back_populates="bids")

    @property
    def author(self) -> str:
        return self.author_user.name


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    jti: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    used: Mapped[bool] = mapped_column(default=False)


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    text: Mapped[str]
