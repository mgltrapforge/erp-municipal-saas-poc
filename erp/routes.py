import os
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify, current_app, send_file, Response
from werkzeug.utils import secure_filename
from . import db
from .models import *
from .security import verify_password, login_required, role_required, log_access
from .services import audit, model_to_dict, safe_commit
from .exports import rows_to_csv, simple_pdf

bp = Blueprint("main", __name__)

MODULES = {
    "people": Person,
    "laws": Law,
    "cost-centers": CostCenter,
    "products": Product,
    "taxes": Tax,
    "lgpd-terms": LgpdTerm,
    "data-inventory": DataInventory,
    "certificates": CertificateA1,
    "documents": Document,
    "workflow": WorkflowProcess,
    "budget": BudgetHearing,
    "hr": HRRecord,
    "health": HealthVisit,
    "education": EducationRecord,
    "tax-assessment": TaxAssessment,
}

FIELDS = {
    "people": ["name", "cpf", "email", "phone", "type"],
    "laws": ["code", "title", "description"],
    "cost-centers": ["code", "name"],
    "products": ["code", "name", "unit"],
    "taxes": ["code", "name", "rate"],
    "lgpd-terms": ["title", "version", "content", "active"],
    "data-inventory": ["area", "data_type", "legal_basis", "retention"],
    "certificates": ["alias", "owner", "status"],
    "workflow": ["name", "bpmn_xml", "status"],
    "budget": ["title", "date", "ppa_link", "loa_link", "notes"],
    "hr": ["person_name", "position", "salary", "esocial_status"],
    "health": ["patient_name", "professional", "voice_note", "framingham_score", "sus_billing_type"],
    "education": ["student_name", "class_name", "attendance", "assessment"],
    "tax-assessment": ["taxpayer_name", "tax_type", "base_value", "calculated_value", "dec_status"],
}

@bp.route("/")
def index():
    if session.get("user"):
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("main.login"))

@bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        user = User.query.filter_by(username=request.form.get("username"), active=True).first()
        if user and verify_password(user.password_hash, request.form.get("password", "")):
            session["user"] = {"id": user.id, "username": user.username, "name": user.name, "role": user.role}
            log_access(user.id, user.username, "login")
            return redirect(url_for("main.dashboard"))
        error = "Usuário ou senha inválidos"
    return render_template("login.html", error=error)

@bp.route("/logout")
@login_required
def logout():
    user = session.get("user")
    if user:
        log_access(user["id"], user["username"], "logout")
    session.clear()
    return redirect(url_for("main.login"))

@bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=session["user"])

@bp.route("/api/summary")
@login_required
def summary():
    return jsonify({
        "pessoas": Person.query.count(),
        "documentos": Document.query.count(),
        "workflows": WorkflowProcess.query.count(),
        "auditorias": AuditLog.query.count(),
        "acessos": AccessLog.query.count(),
        "atendimentos_saude": HealthVisit.query.count(),
        "registros_rh": HRRecord.query.count()
    })

@bp.route("/api/<module>", methods=["GET", "POST"])
@login_required
def collection(module):
    if module not in MODULES:
        return jsonify({"error": "Módulo inválido"}), 404
    Model = MODULES[module]

    if request.method == "POST":
        payload = request.get_json() or {}
        obj = Model()
        for field in FIELDS.get(module, []):
            if field in payload:
                setattr(obj, field, payload[field])
        db.session.add(obj)
        db.session.flush()
        audit(module, obj.id, "INSERT", after=model_to_dict(obj))
        ok, err = safe_commit()
        return jsonify({"ok": ok, "error": err, "item": model_to_dict(obj) if ok else None}), 201 if ok else 400

    rows = Model.query.order_by(Model.id.desc()).limit(500).all()
    return jsonify([model_to_dict(r) for r in rows])

@bp.route("/api/<module>/<int:item_id>", methods=["PUT", "DELETE"])
@login_required
def item(module, item_id):
    if module not in MODULES:
        return jsonify({"error": "Módulo inválido"}), 404
    Model = MODULES[module]
    obj = Model.query.get_or_404(item_id)
    before = model_to_dict(obj)

    if request.method == "DELETE":
        db.session.delete(obj)
        audit(module, item_id, "DELETE", before=before)
        ok, err = safe_commit()
        return jsonify({"ok": ok, "error": err})

    payload = request.get_json() or {}
    for field in FIELDS.get(module, []):
        if field in payload:
            setattr(obj, field, payload[field])
    audit(module, item_id, "UPDATE", before=before, after=model_to_dict(obj))
    ok, err = safe_commit()
    return jsonify({"ok": ok, "error": err, "item": model_to_dict(obj) if ok else None})

@bp.route("/api/audit")
@login_required
@role_required("admin", "auditor")
def audit_logs():
    rows = AuditLog.query.order_by(AuditLog.id.desc()).limit(300).all()
    return jsonify([model_to_dict(r) for r in rows])

@bp.route("/api/access")
@login_required
@role_required("admin", "auditor")
def access_logs():
    rows = AccessLog.query.order_by(AccessLog.id.desc()).limit(300).all()
    return jsonify([model_to_dict(r) for r in rows])

@bp.route("/api/consent", methods=["POST"])
def consent():
    payload = request.get_json() or {}
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    c = Consent(
        person_name=payload.get("person_name", "Visitante"),
        term_version=payload.get("term_version", "1.0"),
        accepted=bool(payload.get("accepted", True)),
        ip=ip
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({"ok": True, "id": c.id})

@bp.route("/api/upload", methods=["POST"])
@login_required
def upload():
    f = request.files.get("file")
    title = request.form.get("title") or (f.filename if f else "Documento")
    if not f:
        return jsonify({"ok": False, "error": "Nenhum arquivo enviado"}), 400

    filename = secure_filename(f.filename)
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    f.save(path)

    ocr_text = ""
    try:
        from PIL import Image
        import pytesseract
        if filename.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff")):
            ocr_text = pytesseract.image_to_string(Image.open(path), lang="por+eng")
    except Exception as exc:
        ocr_text = "OCR indisponível ou Tesseract não instalado: " + str(exc)

    existing = Document.query.filter_by(filename=filename).order_by(Document.version.desc()).first()
    version = existing.version + 1 if existing else 1
    doc = Document(title=title, filename=filename, version=version, mime=f.mimetype, ocr_text=ocr_text, uploaded_by=session["user"]["username"])
    db.session.add(doc)
    db.session.flush()
    audit("documents", doc.id, "INSERT", after=model_to_dict(doc))
    db.session.commit()
    return jsonify({"ok": True, "document": model_to_dict(doc)})

@bp.route("/api/export/<module>/<fmt>")
@login_required
def export_module(module, fmt):
    if module not in MODULES:
        return "Módulo inválido", 404
    Model = MODULES[module]
    rows = Model.query.limit(1000).all()
    headers = [c.name for c in Model.__table__.columns]
    if fmt == "csv":
        return Response(rows_to_csv(rows, headers), mimetype="text/csv", headers={"Content-Disposition": f"attachment;filename={module}.csv"})
    if fmt == "pdf":
        lines = [", ".join([f"{h}: {getattr(r, h)}" for h in headers]) for r in rows]
        return send_file(simple_pdf(f"Exportação {module}", lines), mimetype="application/pdf", as_attachment=True, download_name=f"{module}.pdf")
    return "Formato inválido", 400

@bp.route("/healthz")
def healthz():
    return jsonify({"status": "ok", "service": "erp-municipal-saas-poc"})
