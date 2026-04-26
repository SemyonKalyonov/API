from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.base import Order, Customer
from app.schemas.models import OrderCreate, OrderOut
from app.dependencies import get_current_user, require_role
from app.main import limiter

router = APIRouter()

@router.post("/", response_model=OrderOut, status_code=201)
@limiter.limit("30/minute")
async def create_order(req, order: OrderCreate, db: AsyncSession = Depends(get_db)):
    cust_res = await db.execute(select(Customer).filter(Customer.id == order.customer_id))
    if not cust_res.scalar_one_or_none():
        raise HTTPException(404, "Клиент не найден")
    obj = Order(**order.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj