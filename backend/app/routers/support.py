from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..deps import get_current_user, get_db_session
from ..models import SupportTicket as SupportTicketModel, SupportMessage as SupportMessageModel, User as UserModel
from ..schemas import SupportTicket as SupportTicketSchema, SupportTicketCreate

router = APIRouter(prefix="/support", tags=["support"])


@router.post("/tickets", response_model=SupportTicketSchema, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: SupportTicketCreate, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    ticket = SupportTicketModel(user_id=current_user.id, subject=payload.subject)
    db.add(ticket)
    db.flush()
    msg = SupportMessageModel(ticket_id=ticket.id, author_role="user", message=payload.message)
    db.add(msg)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/tickets", response_model=List[SupportTicketSchema])
def list_tickets(db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    return db.query(SupportTicketModel).filter(SupportTicketModel.user_id == current_user.id).order_by(SupportTicketModel.created_at.desc()).all()


@router.post("/tickets/{ticket_id}/reply")
def reply_ticket(ticket_id: int, message: str, db: Session = Depends(get_db_session), current_user: UserModel = Depends(get_current_user)):
    ticket = db.query(SupportTicketModel).get(ticket_id)
    if not ticket or ticket.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Ticket not found")
    msg = SupportMessageModel(ticket_id=ticket_id, author_role="user", message=message)
    db.add(msg)
    db.commit()
    return {"ok": True}
