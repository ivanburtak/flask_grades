from datetime import datetime
from typing import List, TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .. import db

if TYPE_CHECKING:
    from ..models import User


class Subject(db.Model):
    __tablename__ = 'subjects'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(db.String(120), unique=True)
    description: Mapped[str | None] = mapped_column(db.Text, nullable=True)

    grades: Mapped[List['Grade']] = relationship('Grade', back_populates='subject', lazy='dynamic')

    def __repr__(self):
        return f"<Subject {self.name}>"


class Grade(db.Model):
    __tablename__ = 'grades'
    id: Mapped[int] = mapped_column(primary_key=True)
    score: Mapped[int] = mapped_column()
    comment: Mapped[str | None] = mapped_column(db.Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    subject_id: Mapped[int] = mapped_column(db.ForeignKey('subjects.id'))
    subject: Mapped['Subject'] = relationship('Subject', back_populates='grades')

    owner_id: Mapped[int] = mapped_column(db.ForeignKey('users.id'))
    owner: Mapped['User'] = relationship('User', back_populates='grades')

    def __repr__(self):
        return f"<Grade {self.score} for subject_id={self.subject_id} by owner={self.owner_id}>"
