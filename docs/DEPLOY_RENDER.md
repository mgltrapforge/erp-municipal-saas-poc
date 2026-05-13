# Deploy no Render — ERP Municipal SaaS POC

Este guia publica o projeto no Render usando Flask + Gunicorn + PostgreSQL.

## Arquivos de deploy incluídos

- `render.yaml`
- `Procfile`
- `init_db.py`
- `gunicorn` em `requirements.txt`
- ajuste em `erp/__init__.py` para compatibilidade com `postgres://` e proxy HTTPS

## Atenção

Use `init_db.py` no Render.

Não use `seed.py` em produção, porque ele apaga e recria o banco. O `init_db.py` cria as tabelas e só insere dados demo se o banco ainda estiver vazio.

## 1. Subir projeto para o GitHub

Dentro da pasta do projeto:

```bash
git init
git add .
git commit -m "ERP Municipal SaaS POC pronto para Render"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/erp-municipal-saas-poc.git
git push -u origin main
```

## 2. Deploy pelo Blueprint

No Render:

1. Clique em **New**
2. Clique em **Blueprint**
3. Conecte o repositório do GitHub
4. O Render vai detectar o `render.yaml`
5. Confirme a criação do Web Service e do PostgreSQL
6. Aguarde o build e o deploy

O `render.yaml` já usa:

```bash
pip install -r requirements.txt && python init_db.py
```

e inicia com:

```bash
gunicorn app:app
```

## 3. Primeiro acesso

Abra a URL pública gerada pelo Render.

Login:

```text
Usuário: admin
Senha: admin123
```

Também existem:

```text
auditor / auditor123
operador / operador123
```

## 4. Variáveis de ambiente

Criadas automaticamente pelo `render.yaml`:

```text
DATABASE_URL
SECRET_KEY
FLASK_ENV=production
PYTHON_VERSION=3.11.9
UPLOAD_FOLDER=uploads
```

Se criar Web Service manualmente, configure essas variáveis em **Environment**.

## 5. Banco PostgreSQL

O `render.yaml` cria o banco `erp-municipal-db`.

Se preferir criar manualmente:

1. New > Postgres
2. Copie a Internal Database URL
3. No Web Service, adicione como `DATABASE_URL`

Use a URL interna quando app e banco estiverem na mesma conta/região.

## 6. Problemas comuns

### Build falha com banco

Confira se o PostgreSQL foi criado e se `DATABASE_URL` existe no Web Service.

### Dados desaparecem

Use PostgreSQL. Não use SQLite em produção.

### Uploads somem após redeploy

No plano sem disco persistente, uploads podem ser perdidos. Para produção use:

- Render Persistent Disk
- Amazon S3
- Cloudflare R2
- Google Cloud Storage

### OCR não funciona

OCR real depende do Tesseract instalado no servidor. Para produção, usar Docker customizado com `tesseract-ocr`. Para a POC, o sistema continua funcionando com OCR opcional/simulado.

### Gunicorn no Windows

Gunicorn não roda no Windows puro. Localmente, use:

```bash
python app.py
```

No Render, Gunicorn roda normalmente em Linux.

## 7. Checklist antes da apresentação

1. Abrir URL pública.
2. Fazer login.
3. Criar registro em Pessoas.
4. Ver Auditoria.
5. Ver Logs de Acesso.
6. Testar módulos RH, Saúde, Educação, Planejamento e Arrecadação.
7. Testar exportação CSV/PDF.
8. Enviar documento no GED.
9. Tirar prints das telas principais.

## Observações para edital

- O Render fornece HTTPS automaticamente para o serviço publicado.
- O requisito TIA 942 Tier II/SLA deve ser comprovado com documentação do provedor contratado.
- Integrações oficiais como eSocial, SUS, certificado A1 real e sistemas legados podem ser demonstradas como estrutura nativa/simulada na POC e customizadas pós-contratação.
