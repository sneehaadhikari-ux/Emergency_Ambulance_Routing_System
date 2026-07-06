# Emergency Ambulance Routing System — Web App

A Flask website implementing the SRS use case and class diagrams, with one
model class per file as requested.

## Structure
```
ears_web/
├── app.py                      # Flask routes (the use cases)
├── models/
│   ├── db.py                   # SQLite schema + seed data
│   ├── user.py                 # User (base class) — Login/Logout
│   ├── drivers.py               # Driver — View Route, Update Status
│   ├── operator.py             # Operator — Manage/Assign/Monitor
│   ├── hospital_staff.py       # HospitalStaff — Update Hospital Capacity
│   ├── administrator.py        # Administrator — Manage Users
│   ├── ambulance.py            # Ambulance
│   ├── hospital.py             # Hospital
│   └── emergency_request.py    # EmergencyRequest
├── templates/                  # Jinja2 HTML templates (one per dashboard)
└── static/style.css            # Dispatch-console design system
```

## Run it
```bash
cd ears_web
pip install flask
python3 app.py
```
Then open **http://localhost:5000**. The database (`ears.db`) is created
and seeded automatically on first run.

## Demo accounts
| Role            | Email                | Password  |
|-----------------|-----------------------|-----------|
| Administrator   | admin@ears.com        | admin123  |
| Operator        | operator@ears.com     | op123     |
| Driver          | driver1@ears.com      | drv123    |
| Driver          | driver2@ears.com      | drv456    |
| Hospital Staff  | staff@ears.com        | staff123  |

## What each role sees
- **Operator** — logs new emergency requests, assigns available ambulances,
  and monitors the whole fleet + request list live.
- **Driver** — sees their currently assigned ambulance and active route,
  and can update their status (available/busy/offline).
- **Hospital Staff** — updates bed availability per hospital.
- **Administrator** — adds/removes user accounts of any role.

## Notes
- Passwords are stored in plaintext for simplicity — hash them (e.g. with
  `werkzeug.security` or `bcrypt`) before any real deployment.
- Session-based auth via Flask's built-in `session` (signed cookie);
  swap `app.secret_key` for a real secret in production.
- `EmergencyRequest.set_transported_to()` exists in the model but isn't
  wired into a route yet — add a "mark delivered to hospital" button if
  you want that final step in the flow.
