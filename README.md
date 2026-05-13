# ERP Municipal SaaS POC

Sistema web em Python + JavaScript + HTML + CSS para demonstração POC conforme playbook solicitado.

## O que está implementado

- Arquitetura em camadas:
  - Front-end: HTML/CSS/JS no navegador
  - Servidor de aplicação: Flask
  - Banco de dados: SQLAlchemy, SQLite por padrão, preparado para PostgreSQL
- SaaS web sem instalação no cliente
- Autenticação com sessões
- Controle de perfis: admin, operador, auditor
- Logs de acesso com IP, data/hora e usuário
- Auditoria de inclusão, alteração e exclusão
- LGPD:
  - Termos de uso configuráveis
  - Registro de consentimento
  - Inventário de tratamento de dados pessoais
- Cadastro único:
  - Pessoas
  - Entidades
  - Centros de custo
  - Produtos
  - Tributos
  - Leis
- GED:
  - Upload de documentos
  - Versionamento simples
  - Metadados
  - OCR opcional com Tesseract se instalado
  - Exportação CSV/PDF simplificada
- Workflow:
  - Cadastro de processos BPMN simplificado
  - Etapas e tarefas
- Módulos municipais:
  - Planejamento e orçamento
  - RH
  - Saúde e vigilância
  - Educação
  - Arrecadação
- Base de dados seed simulando uso real para POC
- Interface multi-janela por abas internas no painel
- Compatibilidade visual com navegadores antigos, evitando dependências modernas no front-end

## Limites honestos da POC

Este pacote entrega uma base funcional para demonstração. Alguns requisitos dependem de infraestrutura ou integrações externas e devem ser comprovados/documentados no ambiente real:

- HTTPS/SSL: deve ser ativado no proxy reverso, como Nginx/Cloudflare/Load Balancer.
- TIA 942 Tier II e disponibilidade 99,741%: dependem do provedor de data center/cloud contratado.
- Certificado A1: há repositório e fluxo interno simulado. Assinatura real exige biblioteca/integração ICP-Brasil e certificado válido.
- eSocial, SUS BPA/AIH e sistemas legados: há telas e estrutura de integração simulada.
- IE 11: front-end foi mantido sem framework moderno, mas recomenda-se validação no ambiente final.

## Requisitos

Python 3.10+

## Instalação

```bash
cd erp_municipal_saas_poc
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instalar dependências:

```bash
pip install -r requirements.txt
```

Criar banco e popular base POC:

```bash
python seed.py
```

Rodar:

```bash
python app.py
```

Acesse:

```text
http://127.0.0.1:5000
```

Login inicial:

```text
Usuário: admin
Senha: admin123
```

## Produção

Exemplo com variáveis:

```bash
set FLASK_ENV=production
set SECRET_KEY=troque_esta_chave
set DATABASE_URL=postgresql+psycopg2://usuario:senha@host:5432/erp
python app.py
```

Em produção, rode atrás de HTTPS com proxy reverso.

## Estrutura

```text
app.py
seed.py
requirements.txt
erp/
  __init__.py
  models.py
  services.py
  routes.py
  security.py
  exports.py
  static/
    css/style.css
    js/app.js
  templates/
    base.html
    login.html
    dashboard.html
uploads/
```


## Deploy no Render

Arquivos incluídos:

- `render.yaml`
- `Procfile`
- `init_db.py`

Passos rápidos:

```bash
git init
git add .
git commit -m "ERP Municipal SaaS POC pronto para Render"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/erp-municipal-saas-poc.git
git push -u origin main
```

No Render:

1. New > Blueprint
2. Selecione o repositório
3. Confirme o `render.yaml`
4. Aguarde o deploy

Login inicial:

```text
admin / admin123
```

Guia completo: `docs/DEPLOY_RENDER.md`
