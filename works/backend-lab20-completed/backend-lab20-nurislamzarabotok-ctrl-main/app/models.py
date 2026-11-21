from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]                       # never the password itself

    lots: Mapped[list["Lot"]] = relationship(back_populates="owner_user")
    bids: Mapped[list["Bid"]] = relationship(back_populates="author_user")


class Lot(Base):
    __tablename__ = "lots"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    start_price: Mapped[int]
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    owner_user: Mapped["User"] = relationship(back_populates="lots")
    bids: Mapped[list["Bid"]] = relationship(
        back_populates="lot", cascade="all, delete-orphan"    # the lot goes, its bids go too
    )

    @property
    def owner(self) -> str:
        return self.owner_user.name


class Bid(Base):
    __tablename__ = "bids"

    id: Mapped[int] = mapped_column(primary_key=True)
    lot_id: Mapped[int] = mapped_column(ForeignKey("lots.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    amount: Mapped[int]

    lot: Mapped["Lot"] = relationship(back_populates="bids")
    author_user: Mapped["User"] = relationship(back_populates="bids")

    @property
    def author(self) -> str:
        return self.author_user.name
