import json
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy.exc import SQLAlchemyError

from app.database import SessionLocal
from app import models


def audit_event(action: str, user_id: Optional[int], payload: Dict[str, Any]) -> None:
    """
    Persist audit event to database; if DB write fails, fallback to stdout.
    """
    event = {
        "action": action,
        "user_id": user_id,
        "payload": payload,
        "timestamp": datetime.utcnow().isoformat(),
    }
    try:
        db = SessionLocal()
        log = models.AuditLog(
            action=action,
            user_id=user_id,
            payload_json=json.dumps(payload or {}),
        )
        db.add(log)
        db.commit()
    except SQLAlchemyError:
        print(f"[AUDIT-FAIL-DB] {event}")
    finally:
        try:
            db.close()
        except Exception:
            pass
    print(f"[AUDIT] {event}")
