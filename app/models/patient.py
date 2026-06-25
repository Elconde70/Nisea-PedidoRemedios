from app.extensions import db

from .base import SoftDeleteMixin, TimestampMixin


class Patient(TimestampMixin, SoftDeleteMixin, db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(160), nullable=False)
    administrative_data = db.Column(db.JSON, nullable=False, default=dict)

    requests = db.relationship("MedicationRequest", back_populates="patient", lazy="selectin")

    def __repr__(self):
        return f"<Patient {self.full_name!r}>"
