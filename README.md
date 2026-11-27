# Student Learning Portal

**PROG211 – Object-Oriented Programming 1 · Group Project**
Limkokwing University of Creative Technology, Sierra Leone · Semester 3 (Sept 2026 – Feb 2027)
Examiner: Amandus Benjamin Coker

A desktop application where administrators and instructors manage **students, instructors,
courses, enrolments and grades, assignments and learning resources**. It is written in
Python with advanced OOP, stores everything in **PostgreSQL**, and uses **PyQt6** (only) for the GUI.

| Team member | Role |
|---|---|
| Francis Patrice Amara | Project lead, OOP models, database, GUI |
| _Member 2 name_ | _add your contribution_ |
| _Member 3 name_ | _add your contribution_ |

## Real-world problem (SDG 4 – Quality Education)

Many schools and training centres in Sierra Leone still track enrolment, marks and course
material on paper or loose spreadsheets, which leads to lost records, duplicate students and
grading disputes. This portal gives a small institution one free, offline-capable place to
register learners, run courses, publish learning resources, and record grades with an audit trail.

## Features

- Full CRUD (add / update / delete / search) for 6 entities through forms, tables and buttons
- Dashboard with live totals and per-course average grades (PostgreSQL view)
- Input validation in the model layer and friendly database error messages
- Automatic grade audit trail (PostgreSQL trigger)
- **OOP Showcase** tab that runs live demonstrations of each OOP concept

## Project structure

```
student_learning_portal/
├── main.py              # entry point (GUI)
├── schema.sql           # PostgreSQL schema (tables, constraints, indexes, trigger, views)
├── seed.sql             # optional sample data
├── requirements.txt
├── LICENSE              # MIT
├── slp/
│   ├── person.py        # Person (ABC), Student, Instructor, TeachingAssistant
│   ├── course.py        # Course, Enrollment, Assignment, GRADE_SCALE tuple
│   ├── resource.py      # LearningResource (ABC) + Video/Document/Quiz
│   ├── registry.py      # dict-backed in-memory Registry (add/update/delete/display)
│   ├── database.py      # psycopg2 wrapper, transactions
│   ├── controllers.py   # one controller per entity (polymorphic CRUD) + PortalContext
│   ├── demo.py          # OOP demonstrations (also run from the GUI)
│   └── gui/             # PyQt6: main window, generic CRUD tab, dashboard, showcase
├── tests/               # unittest suites (models + PostgreSQL integration)
└── docs/screenshots/    # GUI screenshots used in the report
```

## Installation and run

1. Install **Python 3.10+** and **PostgreSQL 14+**.
2. Create the database and a user:
   ```sql
   CREATE USER slp WITH PASSWORD 'slp_pass';
   CREATE DATABASE student_portal OWNER slp;
   ```
3. Install dependencies and start:
   ```bash
   pip install -r requirements.txt
   python main.py --seed        # first run: creates tables + sample data
   python main.py               # later runs
   ```
   Or load the schema manually: `psql -U slp -d student_portal -f schema.sql -f seed.sql`.

Connection settings are read from environment variables (defaults in brackets):
`SLP_DB_HOST` [localhost] · `SLP_DB_PORT` [5432] · `SLP_DB_NAME` [student_portal] ·
`SLP_DB_USER` [slp] · `SLP_DB_PASSWORD` [slp_pass]. Change the password for any real deployment.

Run the tests (they recreate the tables, so use a throw-away database):
```bash
python -m unittest -v
python -m slp.demo           # prints all OOP demonstrations in the terminal
```

## Example usage (sample input / output)

**GUI – add a student** (Students tab)

| Input field | Value |
|---|---|
| Student number | bict005 |
| First / Last name | ibrahim / turay |
| Email | ibrahim.sample@example.com |
| Programme / Year | BICT / 1 |

Click **Add** → status bar shows `Students: record added.` and the row `BICT005 · Ibrahim · Turay` appears in the table (names are normalised, student numbers upper-cased).

**Invalid input is rejected**

| Input | Output |
|---|---|
| Email `bad-email` | Dialog: `'bad-email' is not a valid email address.` |
| Student number that already exists | Dialog: `That record already exists (duplicate value).` |
| Grade `150` | Dialog: `Grade must be between 0 and 100.` |
| Delete an instructor who still teaches a course | Dialog: `This record is linked to other data and cannot be changed or removed.` |

**Code – polymorphism** (`python -m slp.demo`)
```
Student          -> Aminata Sesay: learning dashboard for BICT
Instructor       -> Amandus Coker: teaching dashboard for ICT
VideoResource    -> Video 'Sample video' - 25 min          = 25 min
DocumentResource -> Document 'Sample document' - 18 pages  = 36 min
QuizResource     -> Quiz 'Sample quiz' - 10 questions      = 15 min
```

## OOP concepts → where to find them

| Task | Concept | Location |
|---|---|---|
| 2 | ≥ 4 classes; instance, `@classmethod`, `@staticmethod` | `person.py`, `course.py`, `resource.py` |
| 3 | dict + list, tuples (`GRADE_SCALE`), add/update/delete/display | `registry.py`, `course.py` |
| 4 | private `__attributes`, `@property`, setters with validation | every model |
| 5 | single, hierarchical and **multiple (diamond)** inheritance, `super()`, overriding | `person.py` (`TeachingAssistant`) |
| 6 | abstract base classes (`Person`, `LearningResource`, `EntityController`) and polymorphism | `person.py`, `resource.py`, `controllers.py` |
| 7 | PostgreSQL via psycopg2, PK/FK, CHECK, UNIQUE, indexes, trigger, views, transactions | `schema.sql`, `database.py` |
| 1 | PyQt6 forms, tables, CRUD buttons | `slp/gui/` |

## Digital Public Goods (DPG) alignment

| DPG indicator | How this project meets it |
|---|---|
| 1. Relevance to SDGs | Supports **SDG 4 – Quality Education** (records, access to learning resources, transparent grading). |
| 2. Use of approved open licence | Released under the **MIT licence** (`LICENSE`). |
| 3. Clear ownership | Authors and copyright holders named in this README and `LICENSE`. |
| 4. Platform independence | Runs on Windows, Linux and macOS; only open-source components (Python, PyQt6, PostgreSQL, psycopg2). |
| 5. Documentation | This README, in-code docstrings, SQL comments, and a full group report. |
| 6. Mechanism for extracting data | All data lives in standard PostgreSQL tables, exportable with `pg_dump` or `COPY ... TO CSV`. |
| 7. Adherence to privacy and applicable laws | Only the minimum personal data is stored (name, email, programme); no passwords or national IDs; credentials come from environment variables, never from source code; all queries are parameterised (no SQL injection). Sample data uses fictional people. |
| 8. Adherence to standards and best practices | Open standards (SQL, UTF-8), 3NF schema, constraints, automated tests, PEP 8 style. |
| 9. Do no harm | Validation prevents bad grades/emails; destructive actions need confirmation; grade changes are recorded in `grade_audit`; delete of linked data is restricted; accessible UI (labels, tooltips, keyboard shortcut, high-contrast colours, focus outlines). |

## Licence

MIT – see `LICENSE`.
