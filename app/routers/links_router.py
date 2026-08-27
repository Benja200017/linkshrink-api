from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app import crud, schemas
from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.limiter import limiter
from app.models import User

router = APIRouter(tags=["links"])


def _to_link_out(link) -> schemas.LinkOut:
    return schemas.LinkOut(
        code=link.code,
        short_url=f"{settings.base_url}/{link.code}",
        target_url=link.target_url,
        click_count=link.click_count,
        created_at=link.created_at,
    )


@router.post("/links", response_model=schemas.LinkOut, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
def create_link(
    request: Request,
    payload: schemas.LinkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.custom_alias and crud.get_link_by_code(db, payload.custom_alias) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Alias already in use")

    link = crud.create_link(db, current_user, str(payload.target_url), payload.custom_alias)
    return _to_link_out(link)


@router.get("/links", response_model=list[schemas.LinkOut])
def list_links(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    links = crud.list_links_for_owner(db, current_user)
    return [_to_link_out(link) for link in links]


@router.get("/links/{code}/stats", response_model=schemas.LinkStats)
def link_stats(code: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    link = crud.get_link_by_code(db, code)
    if link is None or link.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
    return link


@router.delete("/links/{code}", status_code=status.HTTP_204_NO_CONTENT)
def remove_link(code: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    link = crud.get_link_by_code(db, code)
    if link is None or link.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")
    crud.delete_link(db, link)


@router.get("/{code}", include_in_schema=True)
def redirect_to_target(code: str, db: Session = Depends(get_db)):
    link = crud.get_link_by_code(db, code)
    if link is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short link not found")
    crud.register_click(db, link)
    return RedirectResponse(url=link.target_url, status_code=status.HTTP_302_FOUND)
