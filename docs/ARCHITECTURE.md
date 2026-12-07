# KisanSetu Version 2 Architecture

```text
Vercel
  ↓
Flask (Python)
  ↓
Local SQLite
  ↓
Persistent KisanSetu records
```

## Runtime responsibilities

### Vercel
Runs the root-level Flask application using Vercel's current zero-configuration Flask support.

### Flask
Provides:

- role-based login
- farmer/admin pages
- registration
- queue APIs
- tracking APIs
- effort/lot/rejection APIs
- weather integration

### Local SQLite
Stores application state that must survive application restarts:

- farmers
- bank details
- digital tokens
- slots/registration counts derived from farmers
- shipment tracking
- GPS history
- Farmer Effort Index
- Lot Trace
- rejection records
- current queue token
- next token number

## Queue and token state

The application stores the queue counter and next token number in the `app_state` SQLite table. Allocation and queue updates use the database as the source of truth.
