# Diário de Bordo - TCC (Flet + MVC + Supabase)

## 1. Supabase
1. SQL Editor → cole e execute `database/schema.sql` (tabelas, RLS e gatilho do perfil).
2. Authentication → Sign In / Providers → Email: para testar rápido, desative "Confirm email".
   Se mantiver ativado, o cadastro pede confirmação pelo e-mail antes do primeiro login.
3. Project Settings → API Keys: copie a URL do projeto e a **Publishable key** (nunca a secret/service_role).

## 2. Rodar no computador
```
python -m venv venv
venv\Scripts\activate          (Windows)   |   source venv/bin/activate (Linux/Mac)
pip install -r requirements.txt
copy .env.example .env         (preencha SUPABASE_URL e SUPABASE_KEY)
python main.py                 -> abre http://127.0.0.1:8550
```

## 3. Hospedagem (ex.: Render)
Build: `pip install -r requirements.txt` | Start: `python main.py`
Variáveis de ambiente: `SUPABASE_URL` e `SUPABASE_KEY` (a plataforma define `PORT` sozinha).
Nunca envie o `.env` ao GitHub (já está no `.gitignore`).

## Estrutura MVC
- `models/` dados (`model_*.py`) e acesso ao banco (`sql_*.py`)
- `views/` telas Flet (login, dashboard, cards de atividade com herança)
- `controllers/` regras de negócio, validações e controle de sessão
- `database/` conexão e `schema.sql`
