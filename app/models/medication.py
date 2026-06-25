from sqlalchemy import CheckConstraint, UniqueConstraint, event

from app.extensions import db

from .base import SoftDeleteMixin, TimestampMixin
from .normalization import collapse_spaces, normalize_name, normalize_unit


class Medication(TimestampMixin, SoftDeleteMixin, db.Model):
    __tablename__ = "medications"

    id = db.Column(db.Integer, primary_key=True)
    normalized_name = db.Column(db.String(180), nullable=False, unique=True, index=True)
    display_name = db.Column(db.String(180), nullable=False)

    presentations = db.relationship(
        "MedicationPresentation",
        back_populates="medication",
        lazy="selectin",
        cascade="save-update, merge",
    )
    request_items = db.relationship("MedicationRequestItem", back_populates="medication", lazy="selectin")

    def __repr__(self):
        return f"<Medication {self.display_name!r}>"


class MedicationPresentation(TimestampMixin, SoftDeleteMixin, db.Model):
    __tablename__ = "medication_presentations"
    __table_args__ = (
        UniqueConstraint(
            "medication_id",
            "type",
            "dose_value",
            "dose_unit",
            "default_boxes",
            name="uq_medication_presentation_exact",
        ),
        CheckConstraint("default_boxes > 0", name="ck_presentation_default_boxes_positive"),
        CheckConstraint("use_count >= 0", name="ck_presentation_use_count_not_negative"),
    )

    id = db.Column(db.Integer, primary_key=True)
    medication_id = db.Column(db.Integer, db.ForeignKey("medications.id", ondelete="RESTRICT"), nullable=False, index=True)
    type = db.Column(db.String(80), nullable=False)
    dose_value = db.Column(db.Numeric(10, 3), nullable=False)
    dose_unit = db.Column(db.String(20), nullable=False)
    default_boxes = db.Column(db.Integer, nullable=False, default=1)
    last_used_at = db.Column(db.DateTime(timezone=True), nullable=True)
    use_count = db.Column(db.Integer, nullable=False, default=0)
    is_default = db.Column(db.Boolean, nullable=False, default=False)

    medication = db.relationship("Medication", back_populates="presentations", lazy="joined")
    request_items = db.relationship("MedicationRequestItem", back_populates="presentation", lazy="selectin")

    def __repr__(self):
        return f"<MedicationPresentation {self.type} {self.dose_value} {self.dose_unit}>"


@event.listens_for(Medication, "before_insert")
@event.listens_for(Medication, "before_update")
def normalize_medication(mapper, connection, target):
    target.display_name = collapse_spaces(target.display_name)
    target.normalized_name = normalize_name(target.normalized_name or target.display_name)


@event.listens_for(MedicationPresentation, "before_insert")
@event.listens_for(MedicationPresentation, "before_update")
def normalize_presentation(mapper, connection, target):
    target.type = collapse_spaces(target.type)
    target.dose_unit = normalize_unit(target.dose_unit)
