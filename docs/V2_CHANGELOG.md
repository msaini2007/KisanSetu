# KisanSetu Version 2 Changelog

## Added to the local persistence layer

- SQLite runtime database
- shared `app_state`
- count-backed persistent token allocation
- persistent queue advancement

## Added

- `database.py` SQLite adapter
- SQLite application schema
- database-backed `app_state`
- atomic token allocation
- atomic queue advancement
- `/api/health`
- deployment documentation
- static smoke tests

## Preserved

- original farmer/admin UI
- 12 languages
- bank details
- weather assistance
- live queue UI
- GPS/shipment tracking
- Farmer Effort Index
- Lot Trace
- Explainable Rejection
- role-based access control

## Registration Success Flow Update

- Successful farmer registration now opens a dedicated **Registration Complete** card instead of jumping directly to shipment tracking.
- The card displays the digital token (for example, `P101`), tracking ID (`KG-P101`), farmer name, crop, quantity, and booked slot.
- Added **View Dashboard** and **Track Shipment** actions.
- Added translations for the new success card across all 12 supported languages.
- Registration success details are stored in the Flask session only for the immediate post-registration page, while the actual farmer record remains persisted in SQLite.
- Added `python-dotenv` to the project dependencies so local `.env` loading works consistently.
