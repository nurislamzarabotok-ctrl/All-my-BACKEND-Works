from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.config import settings
from app.deps import CurrentUser, LimitedUser, SessionDep
from app.errors import LotNotFound, NotYourLot
from app.models import Bid, Lot, User
from app.schemas import BidIn, BidOut, LotIn, LotOut, LotPatch
from app.tasks import notify

router = APIRouter(prefix="/lots", tags=["lots"])


def get_lot_or_404(session, lot_id: int) -> Lot:
    lot = session.get(Lot, lot_id)
    if lot is None:
        raise LotNotFound(lot_id)
    return lot


def get_own_lot(session, lot_id: int, user: User) -> Lot:
    lot = get_lot_or_404(session, lot_id)
    if lot.owner_id != user.id:
        raise NotYourLot(lot_id)
    return lot


@router.get("", response_model=list[LotOut])
def list_lots(
    session: SessionDep,
    q: Annotated[str | None, Query(min_length=1, max_length=50)] = None,
    after: Annotated[int | None, Query(ge=0)] = None,
    limit: Annotated[int, Query(ge=1)] = 20,
    offset: Annotated[int, Query(ge=0, deprecated=True)] = 0,
):
    """List auction lots with optional title search (`q`) and cursor pagination (`after`)."""
    limit = min(limit, settings.max_page_size)
    stmt = select(Lot).options(selectinload(Lot.owner_user))
    if q is not None:
        stmt = stmt.where(Lot.title.icontains(q, autoescape=True))
    if after is not None:
        stmt = stmt.where(Lot.id > after)
    stmt = stmt.order_by(Lot.id).limit(limit).offset(offset)
    return session.scalars(stmt).all()


@router.post(
    "",
    response_model=LotOut,
    status_code=201,
    responses={401: {"description": "Not authenticated"}},
)
def create_lot(payload: LotIn, session: SessionDep, user: CurrentUser):
    """Create a new auction lot owned by the signed-in user."""
    lot = Lot(title=payload.title, start_price=payload.start_price, owner_user=user)
    session.add(lot)
    session.commit()
    session.refresh(lot)
    return lot


@router.get(
    "/{lot_id}",
    response_model=LotOut,
    responses={404: {"description": "No lot with this id"}},
)
def get_lot(lot_id: int, session: SessionDep):
    """Get one lot by its id."""
    return get_lot_or_404(session, lot_id)


@router.patch(
    "/{lot_id}",
    response_model=LotOut,
    responses={
        401: {"description": "Not authenticated"},
        403: {"description": "Not your lot"},
        404: {"description": "No lot with this id"},
    },
)
def patch_lot(lot_id: int, payload: LotPatch, session: SessionDep, user: CurrentUser):
    """Update a lot's title or start price. Owner only."""
    lot = get_own_lot(session, lot_id, user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(lot, field, value)
    session.commit()
    session.refresh(lot)
    return lot


@router.delete(
    "/{lot_id}",
    status_code=204,
    responses={
        401: {"description": "Not authenticated"},
        403: {"description": "Not your lot"},
        404: {"description": "No lot with this id"},
    },
)
def delete_lot(lot_id: int, session: SessionDep, user: CurrentUser) -> None:
    """Delete a lot and its bids. Allowed for the lot owner or an admin."""
    lot = get_lot_or_404(session, lot_id)
    if lot.owner_id != user.id and user.role != "admin":
        raise NotYourLot(lot_id)
    session.delete(lot)
    session.commit()


@router.get(
    "/{lot_id}/bids",
    response_model=list[BidOut],
    responses={404: {"description": "No lot with this id"}},
)
def list_bids(lot_id: int, session: SessionDep):
    """List bids on a lot, oldest first."""
    get_lot_or_404(session, lot_id)
    stmt = (
        select(Bid)
        .options(selectinload(Bid.author_user))
        .where(Bid.lot_id == lot_id)
        .order_by(Bid.id)
    )
    return session.scalars(stmt).all()


@router.post(
    "/{lot_id}/bids",
    response_model=BidOut,
    status_code=201,
    responses={
        401: {"description": "Not authenticated"},
        404: {"description": "No lot with this id"},
        429: {"description": "Too many bids per minute"},
    },
)
def create_bid(
    lot_id: int,
    payload: BidIn,
    session: SessionDep,
    user: LimitedUser,
    tasks: BackgroundTasks,
):
    """Place a bid on a lot and notify the lot owner in the background."""
    lot = get_lot_or_404(session, lot_id)
    bid = Bid(lot=lot, author_user=user, amount=payload.amount)
    session.add(bid)
    session.commit()
    session.refresh(bid)
    if lot.owner_id != user.id:
        tasks.add_task(notify, lot.owner_id, f"{user.name} bid {bid.amount} on {lot.title}")
    return bid
