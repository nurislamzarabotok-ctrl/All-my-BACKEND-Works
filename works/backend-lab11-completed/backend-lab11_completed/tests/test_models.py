import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import Room, User
from tests.db import TestSession, fresh_db


def setup_function():
    fresh_db()


def test_tables_have_the_right_names():
    assert User.__tablename__ == "users"
    assert Room.__tablename__ == "rooms"


def test_add_and_commit_gives_an_id():
    with TestSession() as session:
        room = Room(title="general")
        session.add(room)
        session.commit()

        assert room.id == 1


def test_get_returns_the_object_or_none():
    with TestSession() as session:
        session.add(Room(title="general"))
        session.commit()

        assert session.get(Room, 1).title == "general"
        assert session.get(Room, 99) is None


def test_select_in_id_order():
    with TestSession() as session:
        session.add_all([Room(title="general"), Room(title="homework")])
        session.commit()

        rooms = session.scalars(select(Room).order_by(Room.id)).all()

        assert [room.title for room in rooms] == ["general", "homework"]


def test_user_name_is_unique():
    with TestSession() as session:
        session.add(User(name="Aida"))
        session.commit()
        session.add(User(name="Aida"))

        with pytest.raises(IntegrityError):
            session.commit()
