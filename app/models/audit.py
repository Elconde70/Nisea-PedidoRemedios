from app.extensions import db

from .base import utc_now


class AuditEvent(db.Model):
    __tablename__ = "audit_events"

    id = db.Column(db.Integer, primary_key=True)
    user = db.Column(db.String(120), nullable=True)
    action = db.Column(db.String(80), nullable=False, index=True)
    entity = db.Column(db.String(80), nullable=False, index=True)
    entity_id = db.Column(db.String(80), nullable=True, index=True)
    ip_address = db.Column(db.String(45), nullable=True)
    detail = db.Column(db.JSON, nullable=False, default=dict)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now, index=True)

    def __repr__(self):
        return f"<AuditEvent {self.action!r} {self.entity!r}>"
