from sqlalchemy.orm import Session

from ..models import Category, Brand

DEFAULT_CATEGORIES = [
    "Skincare",
    "Makeup",
    "Haircare",
    "Fragrance",
    "Bath & Body",
    "Tools & Brushes",
    "Men's Grooming",
    "Baby Care",
]

DEFAULT_BRANDS = [
    "L'Oreal",
    "Maybelline",
    "Neutrogena",
    "The Ordinary",
    "Huda Beauty",
    "Lakme",
    "Nykaa",
    "Nivea",
    "Dove",
]


def seed_defaults(db: Session) -> None:
    for name in DEFAULT_CATEGORIES:
        if not db.query(Category).filter(Category.name == name).first():
            db.add(Category(name=name))
    for name in DEFAULT_BRANDS:
        if not db.query(Brand).filter(Brand.name == name).first():
            db.add(Brand(name=name))
    db.commit()
