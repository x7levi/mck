from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..deps import get_current_user, get_db_session, require_admin
from ..models import (
    CartItem as CartItemModel,
    Product as ProductModel,
    Order as OrderModel,
    OrderItem as OrderItemModel,
    Payment as PaymentModel,
    PaymentStatus,
    PaymentMethod,
    OrderStatus,
    User as UserModel,
)
from ..schemas import CartItem as CartItemSchema, CartItemUpsert, Order as OrderSchema, OrderCreate
from ..utils.invoice import generate_invoice_pdf

router = APIRouter(prefix="/shop", tags=["cart-orders"])


@router.get("/cart", response_model=List[CartItemSchema])
def get_cart(db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    return db.query(CartItemModel).filter(CartItemModel.user_id == current_user.id).all()


@router.post("/cart", response_model=CartItemSchema, status_code=status.HTTP_201_CREATED)
def add_to_cart(payload: CartItemUpsert, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    product = db.query(ProductModel).get(payload.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock_qty < payload.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    item = (
        db.query(CartItemModel)
        .filter(CartItemModel.user_id == current_user.id, CartItemModel.product_id == payload.product_id)
        .first()
    )
    if item:
        item.quantity = payload.quantity
    else:
        item = CartItemModel(user_id=current_user.id, product_id=payload.product_id, quantity=payload.quantity)
        db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/cart/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_cart(product_id: int, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    item = (
        db.query(CartItemModel)
        .filter(CartItemModel.user_id == current_user.id, CartItemModel.product_id == product_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return


@router.post("/checkout", response_model=OrderSchema, status_code=status.HTTP_201_CREATED)
def checkout(payload: OrderCreate, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    cart_items = db.query(CartItemModel).filter(CartItemModel.user_id == current_user.id).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total_amount = 0.0
    order_items: list[OrderItemModel] = []
    for item in cart_items:
        product = db.query(ProductModel).get(item.product_id)
        if not product or product.stock_qty < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for product {item.product_id}")
        line_total = float(product.price) * item.quantity
        total_amount += line_total
        order_items.append(
            OrderItemModel(
                product_id=product.id,
                product_name=product.name,
                unit_price=product.price,
                quantity=item.quantity,
            )
        )

    order = OrderModel(
        user_id=current_user.id,
        status=OrderStatus.PAID if payload.payment_method in {PaymentMethod.UPI, PaymentMethod.CARD, PaymentMethod.NET_BANKING} else OrderStatus.PENDING,
        total_amount=total_amount,
        currency="INR",
        payment_method=payload.payment_method,
        payment_status=PaymentStatus.SUCCESS,
        shipping_name=payload.shipping_name or current_user.full_name,
        shipping_address_line1=payload.shipping_address_line1 or current_user.address_line1,
        shipping_address_line2=payload.shipping_address_line2 or current_user.address_line2,
        shipping_city=payload.shipping_city or current_user.city,
        shipping_state=payload.shipping_state or current_user.state,
        shipping_postal_code=payload.shipping_postal_code or current_user.postal_code,
        shipping_country=payload.shipping_country or current_user.country,
    )
    db.add(order)
    db.flush()

    for oi in order_items:
        oi.order_id = order.id
        db.add(oi)

    payment = PaymentModel(
        order_id=order.id,
        amount=total_amount,
        currency="INR",
        method=payload.payment_method,
        provider_reference="SIMULATED",
        status=PaymentStatus.SUCCESS,
    )
    db.add(payment)

    for item in cart_items:
        product = db.query(ProductModel).get(item.product_id)
        product.stock_qty -= item.quantity
        db.delete(item)

    db.commit()
    db.refresh(order)

    # Generate invoice
    items = [
        {"name": oi.product_name, "quantity": oi.quantity, "unit_price": float(oi.unit_price)} for oi in order.items
    ]
    invoice_path = f"/workspace/backend/invoices/order_{order.id}.pdf"
    generate_invoice_pdf(invoice_path, order.id, current_user.email, items, total_amount, order.currency)
    order.invoice_path = invoice_path
    db.add(order)
    db.commit()
    db.refresh(order)

    return order


@router.get("/orders", response_model=List[OrderSchema])
def list_my_orders(db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    return db.query(OrderModel).filter(OrderModel.user_id == current_user.id).order_by(OrderModel.created_at.desc()).all()


@router.get("/admin/orders", response_model=List[OrderSchema], dependencies=[Depends(require_admin)])
def list_all_orders(db: Session = Depends(get_db_session)):
    return db.query(OrderModel).order_by(OrderModel.created_at.desc()).all()
