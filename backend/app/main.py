from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, engine, SessionLocal
from .utils.seed import seed_defaults
from .routers import auth as auth_router
from .routers import users as users_router
from .routers import products as products_router
from .routers import wishlist_reviews as wishlist_reviews_router
from .routers import cart_orders as cart_orders_router
from .routers import admin as admin_router
from .routers import support as support_router

app = FastAPI(title="E-Commerce Platform API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.on_event("startup")
def on_startup():
    # Create tables
    Base.metadata.create_all(bind=engine)
    # Seed default categories/brands for cosmetics
    db: Session = SessionLocal()
    try:
        seed_defaults(db)
    finally:
        db.close()


# Routers
app.include_router(auth_router.router)
app.include_router(users_router.router)
app.include_router(products_router.router)
app.include_router(wishlist_reviews_router.router)
app.include_router(cart_orders_router.router)
app.include_router(admin_router.router)
app.include_router(support_router.router)
