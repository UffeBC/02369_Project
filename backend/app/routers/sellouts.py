from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from .. import bakery_time
from ..database import get_session
from ..models import Product, SellOutRecord, SellOutRecordCreate


router = APIRouter(
    prefix="/api/sellouts",
    tags=["sell-outs"],
)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_sell_out(
    data: SellOutRecordCreate,
    session: Session = Depends(get_session),
):
    # Lock first so two clicks at the same moment cannot both record a sell-out.
    session.connection().exec_driver_sql("BEGIN IMMEDIATE")
    product = session.get(Product, data.product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    if not product.active:
        raise HTTPException(status_code=409, detail="Product is disabled.")

    # "Today" is the bakery's day in Copenhagen, not the UTC day (decision D6).
    now = bakery_time.now_utc()
    today = bakery_time.bakery_date(now)
    already_sold_out = session.exec(
        select(SellOutRecord).where(
            SellOutRecord.product_id == data.product_id,
            SellOutRecord.sold_out_at >= bakery_time.utc_start_of_day(today),
            SellOutRecord.sold_out_at < bakery_time.utc_start_of_day(today + timedelta(days=1)),
        )
    ).first()

    if already_sold_out is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product already marked as sold out today",
        )

    record = SellOutRecord(product_id=data.product_id, sold_out_at=now)
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


@router.get("")
def get_sell_outs(session: Session = Depends(get_session)):
    return session.exec(select(SellOutRecord)).all()
