# Helpdesk Ticket Analysis

A MySQL database and Streamlit dashboard that analyzes IT helpdesk tickets. I built it to practice SQL (JOINs, CTEs, window functions) and to turn ticket data into recommendations, based on my experience working a helpdesk at [YOUR SCHOOL/EMPLOYER].

![Dashboard](screenshots/dashboard.png)

## What it does
- Stores users, technicians, categories, and tickets in a relational MySQL database
- Generates 1,500 realistic sample tickets with a Python script (more password resets than hardware issues, busier Mondays, repeat reporters)
- Answers 10+ questions with SQL, such as resolution time by category, technician workload, and month-over-month trends
- Visualizes the results in an interactive Streamlit dashboard with filters

## Database design
![ER diagram](screenshots/er_diagram.png)

| Table | Purpose |
|---|---|
| `users` | People who submit tickets (name, department, email) |
| `technicians` | Helpdesk staff and their specialties |
| `categories` | Ticket types (Password Reset, Hardware, etc.) |
| `tickets` | Each request, with priority, status, and created/resolved times |

## Key findings
<!-- Replace these with the real numbers from YOUR dashboard -->
- Password resets are about 29% of tickets and resolve in under 2 hours on average, so a self-service reset portal would free up technician time.
- Hardware tickets take the longest to resolve (about 58 hours on average).
- Monday is the busiest day, so staffing could be heavier at the start of the week.

## How to run it
Requirements: Python 3, MySQL 8.0+, MySQL Workbench

1. Create the database: open `schema.sql` in MySQL Workbench and run it.
2. Generate sample data: `python3 generate_data.py` (creates `seed_data.sql`).
3. Load the data: open `seed_data.sql` in Workbench and run it.
4. Install libraries: `python3 -m pip install -r requirements.txt`
5. Start the dashboard: `python3 -m streamlit run app.py`, then enter your MySQL password in the sidebar.

## Files
| File | Description |
|---|---|
| `schema.sql` | Creates the database and tables |
| `generate_data.py` | Generates the sample data |
| `queries.sql` | 10+ analysis queries, each commented with the question it answers |
| `app.py` | Streamlit dashboard |

## Tools used
Python, pandas, SQLAlchemy, Streamlit, MySQL, MySQL Workbench

## Notes
All data is randomly generated. No real tickets or personal information are used.
