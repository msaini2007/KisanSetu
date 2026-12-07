# Local and Vercel Deployment

## Target architecture

```text
Local SQLite / Vercel → Flask → Local SQLite
```

## 1. Local startup

Run `scripts\start_windows.bat` or start `app.py` with the Python virtual environment.

The default database is `kisansetu.db`.

## 2. Environment variables

Set these for Production, Preview and Development as appropriate:

```text
SECRET_KEY=<long-random-secret>
ADMIN_USERNAME=<admin-username>
ADMIN_PASSWORD=<strong-admin-password>
```

## 6. Health check

Open:

```text
https://YOUR-APP.vercel.app/api/health
```

Expected response contains:

```json
{
  "ok": true,
  "database": "ok",
  "storage": "Local SQLite"
}
```

## 7. First functional test

1. Open login page.
2. Select Farmer.
3. Register a farmer.
4. Record the generated token.
5. Log in with mobile + token.
6. Log out.
7. Log in as Admin.
8. Advance the queue.
9. Register another farmer.
10. Confirm the new token and queue state remain available after refreshing the page.
