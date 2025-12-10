from datetime import datetime
from typing import List
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import Mapped, mapped_column, relationship
from . import db


class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(db.String(80), unique=True)
    email: Mapped[str | None] = mapped_column(db.String(120), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(db.String(128))
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    grades: Mapped[List['Grade']] = relationship('Grade', back_populates='owner', lazy='dynamic')

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"
