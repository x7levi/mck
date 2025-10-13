from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..deps import get_current_user, get_db_session
from ..models import User as UserModel
from ..schemas import User as UserSchema, UserProfileUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserSchema)
def get_me(current_user: UserModel = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserSchema)
def update_profile(update: UserProfileUpdate, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    for field, value in update.dict(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    return current_user
