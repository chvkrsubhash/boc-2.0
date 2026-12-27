# BOC 2.0 — Banking Simulator

Educational banking simulator inspired by the original Python CLI project. **No real money, payments, bank accounts or cards are involved.**

## Requirements
Python 3.11+, Node.js 20+, npm.

## Run backend (Windows PowerShell)
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```
Linux/macOS: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && cp .env.example .env && uvicorn app.main:app --reload --port 8000`

API docs: http://localhost:8000/docs

## Create an admin
With backend venv active: `python -m app.create_admin`
Use a unique admin email and a strong password. Do not expose this command as a public endpoint.

## Run frontend (second terminal)
```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```
On Windows, copy `.env.local.example` to `.env.local` manually.
Open http://localhost:3000

## Included in this starter
- Customer registration and login
- Savings/current demo account creation
- Balance dashboard
- Simulated cash/cheque/DD deposits
- Simulated ATM/debit/credit/cash withdrawals
- Transaction history and unique 8-character references
- Separate admin dashboard with users, transaction and platform totals
- Argon2 password hashing and role-protected admin APIs
- Atomic database transaction updates

Local development uses SQLite. Set `DATABASE_URL` to a PostgreSQL connection string for deployment.

## Upload to GitHub
1. Extract `BOC-2.0-starter.zip`.
2. Create a GitHub repository named `boc-2.0`.
3. Upload the *contents* of the extracted `BOC-2.0` folder to the repository root (not the ZIP itself).
4. Ensure `.env`, `.env.local`, `.venv`, `node_modules`, and database files are not uploaded.
5. Configure environment variables on hosting services; never commit secrets.

## Production checklist
This is an MVP starter, not a production banking system. Before public deployment add secure HttpOnly cookie sessions + CSRF protection, email-delivered OTP, rate limiting, admin MFA, audit logs, database migrations, backups, monitoring, security review and privacy/legal review. This starter uses bearer tokens in localStorage for ease of local testing; replace that before production.
