from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..deps import require_admin, get_db_session
from ..models import Product as ProductModel, Category, Brand, ProductImage
from ..schemas import Product as ProductSchema, ProductCreate, ProductUpdate, Category as CategorySchema, Brand as BrandSchema

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/categories", response_model=List[CategorySchema])
def list_categories(db: Session = Depends(get_db_session)):
    return db.query(Category).order_by(Category.name.asc()).all()


@router.get("/brands", response_model=List[BrandSchema])
def list_brands(db: Session = Depends(get_db_session)):
    return db.query(Brand).order_by(Brand.name.asc()).all()


@router.get("", response_model=List[ProductSchema])
def list_products(
    q: Optional[str] = Query(default=None, description="Search query"),
    category_id: Optional[int] = None,
    brand_id: Optional[int] = None,
    type: Optional[str] = Query(default=None, description="Cosmetics type, e.g., serum, lipstick"),
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    db: Session = Depends(get_db_session),
):
    query = db.query(ProductModel)
    if q:
        query = query.filter(ProductModel.name.ilike(f"%{q}%"))
    if category_id:
        query = query.filter(ProductModel.category_id == category_id)
    if brand_id:
        query = query.filter(ProductModel.brand_id == brand_id)
    if type:
        query = query.filter(ProductModel.type.ilike(f"%{type}%"))
    if min_price is not None:
        query = query.filter(ProductModel.price >= min_price)
    if max_price is not None:
        query = query.filter(ProductModel.price <= max_price)

    return query.order_by(ProductModel.created_at.desc()).all()


@router.get("/{slug}", response_model=ProductSchema)
def get_product(slug: str, db: Session = Depends(get_db_session)):
    product = db.query(ProductModel).filter(ProductModel.slug == slug).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


@router.post("", response_model=ProductSchema, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
def create_product(payload: ProductCreate, db: Session = Depends(get_db_session)):
    existing = db.query(ProductModel).filter(ProductModel.slug == payload.slug).first()
    if existing:
        raise HTTPException(status_code=400, detail="Slug already exists")
    product = ProductModel(
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        price=payload.price,
        currency=payload.currency,
        brand_id=payload.brand_id,
        category_id=payload.category_id,
        type=payload.type,
        stock_qty=payload.stock_qty,
        sku=payload.sku,
    )
    db.add(product)
    db.commit()
    db.refresh(product)

    for url in payload.image_urls:
        db.add(ProductImage(product_id=product.id, url=url))
    db.commit()
    db.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductSchema, dependencies=[Depends(require_admin)])
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db_session)):
    product = db.query(ProductModel).get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    for field, value in payload.dict(exclude_unset=True).items():
        setattr(product, field, value)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product
