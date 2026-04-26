from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.base import Product
from app.schemas.models import ProductCreate, ProductOut, PaginatedResponse
from app.dependencies import get_current_user, require_role

router = APIRouter()


@router.get("/", response_model=PaginatedResponse)
async def get_products(
        page: int = Query(1, ge=1), limit: int = Query(10, le=100),
        sort_by: str = Query("id"), sort_order: str = Query("asc"),
        filter_name: str | None = Query(None),
        db: AsyncSession = Depends(get_db)
):
    offset = (page - 1) * limit
    query = select(Product)
    if filter_name: query = query.filter(Product.name.ilike(f"%{filter_name}%"))

    sort_col = getattr(Product, sort_by, Product.id)
    query = query.order_by(sort_col.asc() if sort_order == "asc" else sort_col.desc())

    total_q = await db.execute(select(func.count()).select_from(query.subquery()))
    total = total_q.scalar()

    result = await db.execute(query.offset(offset).limit(limit))
    items = [ProductOut.model_validate(p) for p in result.scalars().all()]
    return {"items": items, "total": total, "page": page, "limit": limit}


@router.post("/", response_model=ProductOut, status_code=201)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    new_prod = Product(**product.model_dump())
    db.add(new_prod)
    await db.commit()
    await db.refresh(new_prod)
    return new_prod


@router.get("/export")
async def export_products(fmt: str = Query("csv", regex="^(csv|xlsx)$"), db: AsyncSession = Depends(get_db)):
    from app.utils.export import export_to_csv, export_to_excel
    res = await db.execute(select(Product))
    data = [{"id": p.id, "name": p.name, "price": p.price, "stock": p.stock} for p in res.scalars().all()]
    return export_to_csv(data, "products.csv") if fmt == "csv" else export_to_excel(data, "products.xlsx")