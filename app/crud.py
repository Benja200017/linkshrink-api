import secrets
import string

from sqlalchemy.orm import Session

from app.config import settings
from app.models import Link, User

_ALPHABET = string.ascii_letters + string.digits


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()


def create_user(db: Session, username: str, hashed_password: str) -> User:
    user = User(username=username, hashed_password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _generate_code(length: int = settings.code_length) -> str:
    return "".join(secrets.choice(_ALPHABET) for _ in range(length))


def get_link_by_code(db: Session, code: str) -> Link | None:
    return db.query(Link).filter(Link.code == code).first()


def create_link(db: Session, owner: User, target_url: str, custom_alias: str | None) -> Link:
    if custom_alias:
        code = custom_alias
    else:
        code = _generate_code()
        while get_link_by_code(db, code) is not None:
            code = _generate_code()

    link = Link(code=code, target_url=target_url, owner_id=owner.id)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def list_links_for_owner(db: Session, owner: User) -> list[Link]:
    return db.query(Link).filter(Link.owner_id == owner.id).order_by(Link.created_at.desc()).all()


def delete_link(db: Session, link: Link) -> None:
    db.delete(link)
    db.commit()


def register_click(db: Session, link: Link) -> None:
    link.click_count += 1
    db.add(link)
    db.commit()
