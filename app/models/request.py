import hashlib
import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, UniqueConstraint, event
from sqlalchemy.orm import Session

from app.extensions import db

from .base import TimestampMixin
from .normalization import collapse_spaces, normalize_email, normalize_unit


class MedicationRequest(TimestampMixin, db.Model):
    __tablename__ = "medication_requests"
    __table_args__ = (
        UniqueConstraint("public_code", name="uq_medication_request_public_code"),
        UniqueConstraint("idempotency_hash", name="uq_medication_request_idempotency_hash"),
    )

    id = db.Column(db.Integer, primary_key=True)
    public_code = db.Column(db.String(32), nullable=False, index=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id", ondelete="RESTRICT"), nullable=False, index=True)
    status = db.Column(db.String(32), nullable=False, default="PENDING", index=True)
    subject = db.Column(db.String(240), nullable=False)
    generated_html = db.Column(db.Text, nullable=True)
    idempotency_hash = db.Column(db.String(64), nullable=False, index=True)

    patient = db.relationship("Patient", back_populates="requests", lazy="joined")
    doctor = db.relationship("Doctor", back_populates="requests", lazy="joined")
    items = db.relationship(
        "MedicationRequestItem",
        back_populates="request",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    outbox_messages = db.relationship(
        "OutboxMessage",
        back_populates="request",
        lazy="selectin",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<MedicationRequest {self.public_code!r}>"


class MedicationRequestItem(TimestampMixin, db.Model):
    __tablename__ = "medication_request_items"
    __table_args__ = (
        CheckConstraint("boxes > 0", name="ck_request_item_boxes_positive"),
    )

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("medication_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    medication_id = db.Column(db.Integer, db.ForeignKey("medications.id", ondelete="RESTRICT"), nullable=False, index=True)
    presentation_id = db.Column(db.Integer, db.ForeignKey("medication_presentations.id", ondelete="SET NULL"), nullable=True, index=True)
    medication_name = db.Column(db.String(180), nullable=False)
    presentation_type = db.Column(db.String(80), nullable=False)
    dose_value = db.Column(db.Numeric(10, 3), nullable=False)
    dose_unit = db.Column(db.String(20), nullable=False)
    boxes = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(32), nullable=False, default="REQUESTED", index=True)

    request = db.relationship("MedicationRequest", back_populates="items", lazy="joined")
    medication = db.relationship("Medication", back_populates="request_items", lazy="joined")
    presentation = db.relationship("MedicationPresentation", back_populates="request_items", lazy="joined")

    def __repr__(self):
        return f"<MedicationRequestItem {self.medication_name!r}>"


class OutboxMessage(TimestampMixin, db.Model):
    __tablename__ = "outbox_messages"
    __table_args__ = (
        CheckConstraint("attempts >= 0", name="ck_outbox_attempts_not_negative"),
    )

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey("medication_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    recipient = db.Column(db.String(254), nullable=False)
    subject = db.Column(db.String(240), nullable=False)
    html_body = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(32), nullable=False, default="PENDING", index=True)
    attempts = db.Column(db.Integer, nullable=False, default=0)
    last_error = db.Column(db.Text, nullable=True)
    sent_at = db.Column(db.DateTime(timezone=True), nullable=True)

    request = db.relationship("MedicationRequest", back_populates="outbox_messages", lazy="joined")

    def __repr__(self):
        return f"<OutboxMessage {self.recipient!r} {self.status!r}>"


def generate_public_code():
    today = datetime.utcnow().strftime("%Y%m%d")
    suffix = uuid.uuid4().hex[:6].upper()
    return f"REQ-{today}-{suffix}"


def build_idempotency_hash(patient_id, doctor_id, items):
    payload_parts = [str(patient_id or ""), str(doctor_id or "")]
    for item in sorted(items, key=lambda value: (
        value.medication_name,
        value.presentation_type,
        str(value.dose_value),
        value.dose_unit,
        str(value.boxes),
    )):
        payload_parts.extend([
            item.medication_name,
            item.presentation_type,
            str(item.dose_value),
            item.dose_unit,
            str(item.boxes),
        ])
    payload = "|".join(payload_parts)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@event.listens_for(MedicationRequest, "before_insert")
def prepare_request(mapper, connection, target):
    if not target.public_code:
        target.public_code = generate_public_code()
    target.subject = collapse_spaces(target.subject)
    if not target.idempotency_hash:
        target.idempotency_hash = build_idempotency_hash(target.patient_id, target.doctor_id, target.items)


@event.listens_for(MedicationRequestItem, "before_insert")
@event.listens_for(MedicationRequestItem, "before_update")
def normalize_request_item(mapper, connection, target):
    target.medication_name = collapse_spaces(target.medication_name)
    target.presentation_type = collapse_spaces(target.presentation_type)
    target.dose_unit = normalize_unit(target.dose_unit)


@event.listens_for(OutboxMessage, "before_insert")
@event.listens_for(OutboxMessage, "before_update")
def normalize_outbox(mapper, connection, target):
    target.recipient = normalize_email(target.recipient)
    target.subject = collapse_spaces(target.subject)


@event.listens_for(Session, "before_flush")
def ensure_requests_have_items(session, flush_context, instances):
    for obj in session.new.union(session.dirty):
        if isinstance(obj, MedicationRequest) and not obj.items:
            raise ValueError("MedicationRequest must have at least one item.")
