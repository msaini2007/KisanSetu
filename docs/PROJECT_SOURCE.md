# Project Source

The Version 2 application is based on the supplied KisanSetu Flask source (`KisanSetu(6).py`) and the deployed Flask version reviewed before this update.

Preserved areas include:

- original UI
- 12-language translations
- farmer/admin separation
- bank details
- registration and slot booking
- queue UI
- weather assistance
- GPS/shipment tracking
- Farmer Effort Index
- Lot Trace
- Explainable Rejection

Changed in Version 2:

- SQLite database added
- queue state moved to persistent storage
- token allocation moved to persistent storage
- database health endpoint added
- local startup configuration
