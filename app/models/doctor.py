from sqlalchemy import event

from app.extensions import db

from .base import SoftDeleteMixin, TimestampMixin
from .normalization import collapse_spaces, normalize_email


class Doctor(TimestampMixin, SoftDeleteMixin, db.Model):
    __tablename__ = "doctors"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(20), nullable=False, default="")
    full_name = db.Column(db.String(160), nullable=False)
    email = db.Column(db.String(254), nullable=False, unique=True, index=True)

    requests = db.relationship("MedicationRequest", back_populates="doctor", lazy="selectin")

    def __repr__(self):
        return f"<Doctor {self.email!r}>"


@event.listens_for(Doctor, "before_insert")
@event.listens_for(Doctor, "before_update")
def normalize_doctor(mapper, connection, target):
    target.title = collapse_spaces(target.title)
    target.full_name = collapse_spaces(target.full_name)
    target.email = normalize_email(target.email)
