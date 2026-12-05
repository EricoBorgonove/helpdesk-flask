# HelpDesk — Python Pro
Professor Érico Borgonove | Laboratório de 3 horas

Sistema web para registro de problemas de TI, com CRUD, categorias, prioridades, acompanhamento e dashboard. Projeto didático local, sem autenticação: não publicar na internet sem adicionar controle de acesso, tratamento de erros, migrações e configuração de produção.

## Preparação antes da aula
Python 3.11+ e PostgreSQL instalado ou Docker com Compose. VS Code opcional.

### 1. Ambiente virtual
Windows PowerShell:
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
```
Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
cp .env.example .env
```
Todos:
```bash
python -m pip install -r requirements.txt
python -c "import secrets; print(secrets.token_hex(32))"
```
Copie a chave gerada para SECRET_KEY em .env. Nunca publique .env.

### 2. Banco de dados
Com Docker: `docker compose up -d` (aguarde o PostgreSQL iniciar).
Alternativamente, execute no pgAdmin ou psql, conectado ao banco postgres:
```sql
CREATE DATABASE helpdesk;
```
Ajuste DATABASE_URL no .env com sua senha real (caracteres especiais devem ser codificados na URI). Não execute as duas alternativas ao mesmo tempo na mesma porta.
```bash
flask --app app init-db
flask --app app run --debug
```
Abra http://127.0.0.1:5000. O comando init-db cria tabelas e quatro categorias. Pode ser executado novamente sem duplicar categorias. Não é uma ferramenta de migração.

## Arquitetura
Navegador → Flask (HTTP) → SQLAlchemy → PostgreSQL.
Flask também renderiza HTML com Jinja2. CSS local evita depender de CDN.
- config.py: configuração por variáveis de ambiente.
- models.py: classes ORM e relacionamento 1:N.
- app.py: fábrica da aplicação, validação, rotas e transações.
- templates/base.html: estrutura compartilhada.
- dashboard.html: totalizadores e listagem recente.
- listar.html e tabela.html: listagem e filtro.
- formulario.html: formulário reutilizado para criar e editar.
- detalhes.html: visualização, atualização de status e exclusão.
- static/css/style.css: layout responsivo.
- tests/test_app.py: testes de integração utilizando SQLite em memória.

## Rotas
| Método | Rota | Objetivo |
|---|---|---|
| GET | / | Dashboard |
| GET | /chamados | Listar e filtrar |
| GET/POST | /chamados/novo | Criar |
| GET | /chamados/1 | Detalhes |
| GET/POST | /chamados/1/editar | Editar |
| POST | /chamados/1/status | Alterar status |
| POST | /chamados/1/excluir | Excluir |

## Testes
```bash
python -m unittest discover -s tests -v
```
Os testes não alteram o banco PostgreSQL. Após os testes, faça também a validação manual no PostgreSQL: abrir, editar, resolver, filtrar e excluir um chamado.

## Roteiro de 180 minutos
Veja ROTEIRO_AULA.md. Recomenda-se entregar CSS e HTML básicos previamente, priorizando Python, HTTP e persistência na aula.
