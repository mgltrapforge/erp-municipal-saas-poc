from erp import create_app, db
from erp.models import *
from erp.security import hash_password

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    admin = User(username="admin", name="Administrador POC", role="admin", password_hash=hash_password("admin123"), active=True)
    auditor = User(username="auditor", name="Servidor Auditor", role="auditor", password_hash=hash_password("auditor123"), active=True)
    operador = User(username="operador", name="Operador Municipal", role="operador", password_hash=hash_password("operador123"), active=True)
    db.session.add_all([admin, auditor, operador])

    ent = Entity(name="Prefeitura Municipal Demo", cnpj="00.000.000/0001-00", fiscal_year=2026)
    db.session.add(ent)

    people = [
        Person(name="Maria Oliveira", cpf="111.222.333-44", email="maria@example.com", phone="22999990001", type="contribuinte"),
        Person(name="João Souza", cpf="222.333.444-55", email="joao@example.com", phone="22999990002", type="servidor"),
        Person(name="Ana Lima", cpf="333.444.555-66", email="ana@example.com", phone="22999990003", type="aluno"),
        Person(name="Carlos Mendes", cpf="444.555.666-77", email="carlos@example.com", phone="22999990004", type="paciente"),
    ]
    db.session.add_all(people)

    db.session.add_all([
        Law(code="LOA-2026", title="Lei Orçamentária Anual 2026", description="Lei simulada para POC"),
        CostCenter(code="SAUDE", name="Secretaria de Saúde"),
        CostCenter(code="EDUC", name="Secretaria de Educação"),
        CostCenter(code="FAZ", name="Secretaria de Fazenda"),
        Product(code="MED001", name="Kit Atendimento Básico", unit="un"),
        Tax(code="IPTU", name="Imposto Predial Territorial Urbano", rate=1.2),
        Tax(code="ITBI", name="Imposto sobre Transmissão de Bens Imóveis", rate=2.0),
    ])

    db.session.add_all([
        LgpdTerm(title="Termo de Uso POC", version="1.0", content="Termos configuráveis para uso do ERP Municipal."),
        DataInventory(area="RH", data_type="Dados funcionais e salariais", legal_basis="Obrigação legal", retention="20 anos"),
        DataInventory(area="Saúde", data_type="Dados de atendimento e triagem", legal_basis="Tutela da saúde", retention="Conforme norma SUS"),
        CertificateA1(alias="certificado_demo", owner="Prefeitura Municipal Demo", status="simulado")
    ])

    db.session.add_all([
        BudgetHearing(title="Audiência PPA 2026-2029", date="2026-05-20", ppa_link="PPA-DEMO", loa_link="LOA-2026", notes="Registro de participação popular."),
        HRRecord(person_name="João Souza", position="Analista Administrativo", salary=4800.00, esocial_status="Pendente validação"),
        HealthVisit(patient_name="Carlos Mendes", professional="Equipe multiprofissional", voice_note="Paciente relata dor leve.", framingham_score=12, sus_billing_type="BPA"),
        EducationRecord(student_name="Ana Lima", class_name="5º Ano A", attendance=96, assessment="Avaliação adaptada PNE registrada."),
        TaxAssessment(taxpayer_name="Maria Oliveira", tax_type="IPTU", base_value=280000, calculated_value=3360, dec_status="Domicílio eletrônico ativo"),
        WorkflowProcess(name="Compra de Medicamentos", bpmn_xml="<process><task>Solicitar</task><task>Aprovar</task><task>Empenhar</task></process>", status="ativo")
    ])

    db.session.commit()
    print("Base POC criada com sucesso.")
