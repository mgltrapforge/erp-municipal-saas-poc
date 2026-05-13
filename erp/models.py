from datetime import datetime
from . import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    name = db.Column(db.String(160), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="operador")
    password_hash = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True)

class AccessLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    username = db.Column(db.String(80))
    ip = db.Column(db.String(80))
    action = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80))
    table_name = db.Column(db.String(120))
    record_id = db.Column(db.String(80))
    operation = db.Column(db.String(20))
    before = db.Column(db.Text)
    after = db.Column(db.Text)
    ip = db.Column(db.String(80))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Entity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(180), nullable=False)
    cnpj = db.Column(db.String(30), unique=True)
    fiscal_year = db.Column(db.Integer, default=2026)

class Person(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(180), nullable=False)
    cpf = db.Column(db.String(30), unique=True)
    email = db.Column(db.String(180))
    phone = db.Column(db.String(40))
    type = db.Column(db.String(60))

class Law(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)

class CostCenter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True)
    name = db.Column(db.String(180))

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True)
    name = db.Column(db.String(180))
    unit = db.Column(db.String(30))

class Tax(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True)
    name = db.Column(db.String(180))
    rate = db.Column(db.Float)

class LgpdTerm(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180))
    version = db.Column(db.String(30))
    content = db.Column(db.Text)
    active = db.Column(db.Boolean, default=True)

class Consent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    person_name = db.Column(db.String(180))
    term_version = db.Column(db.String(30))
    accepted = db.Column(db.Boolean, default=True)
    accepted_at = db.Column(db.DateTime, default=datetime.utcnow)
    ip = db.Column(db.String(80))

class DataInventory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    area = db.Column(db.String(120))
    data_type = db.Column(db.String(200))
    legal_basis = db.Column(db.String(200))
    retention = db.Column(db.String(120))

class CertificateA1(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    alias = db.Column(db.String(120))
    owner = db.Column(db.String(180))
    status = db.Column(db.String(60))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180))
    filename = db.Column(db.String(255))
    version = db.Column(db.Integer, default=1)
    mime = db.Column(db.String(100))
    ocr_text = db.Column(db.Text)
    uploaded_by = db.Column(db.String(80))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class WorkflowProcess(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(180))
    bpmn_xml = db.Column(db.Text)
    status = db.Column(db.String(40), default="rascunho")

class BudgetHearing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180))
    date = db.Column(db.String(20))
    ppa_link = db.Column(db.String(80))
    loa_link = db.Column(db.String(80))
    notes = db.Column(db.Text)

class HRRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    person_name = db.Column(db.String(180))
    position = db.Column(db.String(120))
    salary = db.Column(db.Float)
    esocial_status = db.Column(db.String(80))

class HealthVisit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(180))
    professional = db.Column(db.String(180))
    voice_note = db.Column(db.Text)
    framingham_score = db.Column(db.Integer)
    sus_billing_type = db.Column(db.String(40))

class EducationRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(180))
    class_name = db.Column(db.String(80))
    attendance = db.Column(db.Integer)
    assessment = db.Column(db.Text)

class TaxAssessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    taxpayer_name = db.Column(db.String(180))
    tax_type = db.Column(db.String(40))
    base_value = db.Column(db.Float)
    calculated_value = db.Column(db.Float)
    dec_status = db.Column(db.String(100))
