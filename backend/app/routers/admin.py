from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..deps import require_admin, get_db_session
from ..models import Order as OrderModel, OrderItem as OrderItemModel, Product as ProductModel

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/inventory")
def inventory(db: Session = Depends(get_db_session)):
    items = db.query(ProductModel).with_entities(ProductModel.id, ProductModel.name, ProductModel.stock_qty).all()
    return [
        {"product_id": pid, "name": name, "stock_qty": stock}
        for pid, name, stock in items
    ]


@router.get("/sales-report")
def sales_report(days: int = 30, db: Session = Depends(get_db_session)):
    since = datetime.utcnow() - timedelta(days=days)
    totals = (
        db.query(func.sum(OrderModel.total_amount))
        .filter(OrderModel.created_at >= since)
        .scalar()
    ) or 0

    top_products = (
        db.query(OrderItemModel.product_name, func.sum(OrderItemModel.quantity).label("qty"))
        .join(OrderModel, OrderItemModel.order_id == OrderModel.id)
        .filter(OrderModel.created_at >= since)
        .group_by(OrderItemModel.product_name)
        .order_by(func.sum(OrderItemModel.quantity).desc())
        .limit(10)
        .all()
    )

    return {
        "period_days": days,
        "total_sales": float(totals),
        "top_products": [{"name": name, "quantity": int(qty)} for name, qty in top_products],
    }
