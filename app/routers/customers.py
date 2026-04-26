from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.base import Customer
from app.schemas.models import CustomerCreate, CustomerOut
from app.dependencies import get_current_user

router = APIRouter()

@router.post("/", response_model=CustomerOut, status_code=201)
async def create_customer(c: CustomerCreate, db: AsyncSession = Depends(get_db)):
    obj = Customer(**c.model_dump())
    db.add(obj)
    await db.commit()
    await db.refresh(obj)
    return obj

@router.get("/", response_model=list[CustomerOut])
async def get_customers(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Customer).order_by(Customer.id.desc()))
    return [CustomerOut.model_validate(r) for r in res.scalars().all()]