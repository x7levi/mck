from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..deps import get_current_user, get_db_session
from ..models import WishlistItem as WishlistItemModel, Review as ReviewModel, Product as ProductModel, User as UserModel
from ..schemas import WishlistItem as WishlistItemSchema, Review as ReviewSchema, ReviewCreate

router = APIRouter(prefix="/user", tags=["user-content"])


@router.get("/wishlist", response_model=List[WishlistItemSchema])
def list_wishlist(db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    return db.query(WishlistItemModel).filter(WishlistItemModel.user_id == current_user.id).all()


@router.post("/wishlist/{product_id}", response_model=WishlistItemSchema, status_code=status.HTTP_201_CREATED)
def add_wishlist(product_id: int, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    product = db.query(ProductModel).get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    existing = (
        db.query(WishlistItemModel)
        .filter(WishlistItemModel.user_id == current_user.id, WishlistItemModel.product_id == product_id)
        .first()
    )
    if existing:
        return existing
    item = WishlistItemModel(user_id=current_user.id, product_id=product_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/wishlist/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_wishlist(product_id: int, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    item = (
        db.query(WishlistItemModel)
        .filter(WishlistItemModel.user_id == current_user.id, WishlistItemModel.product_id == product_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return


@router.get("/products/{product_id}/reviews", response_model=List[ReviewSchema])
def list_reviews(product_id: int, db: Session = Depends(get_db_session)):
    return db.query(ReviewModel).filter(ReviewModel.product_id == product_id).all()


@router.post("/products/{product_id}/reviews", response_model=ReviewSchema, status_code=status.HTTP_201_CREATED)
def submit_review(product_id: int, payload: ReviewCreate, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    product = db.query(ProductModel).get(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    existing = (
        db.query(ReviewModel)
        .filter(ReviewModel.user_id == current_user.id, ReviewModel.product_id == product_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Review already submitted")
    review = ReviewModel(
        user_id=current_user.id,
        product_id=product_id,
        rating=payload.rating,
        title=payload.title,
        comment=payload.comment,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
