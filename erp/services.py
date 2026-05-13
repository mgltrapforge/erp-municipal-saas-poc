import json
from flask import request, session
from . import db
from .models import AuditLog

def audit(table_name, record_id, operation, before=None, after=None):
    user = session.get("user") or {}
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    db.session.add(AuditLog(
        username=user.get("username", "sistema"),
        table_name=table_name,
        record_id=str(record_id),
        operation=operation,
        before=json.dumps(before, ensure_ascii=False) if before else None,
        after=json.dumps(after, ensure_ascii=False) if after else None,
        ip=ip
    ))

def model_to_dict(obj):
    data = {}
    for col in obj.__table__.columns:
        val = getattr(obj, col.name)
        data[col.name] = str(val) if val is not None else None
    return data

def safe_commit():
    try:
        db.session.commit()
        return True, None
    except Exception as exc:
        db.session.rollback()
        return False, str(exc)
