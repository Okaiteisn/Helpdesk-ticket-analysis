# Helpdesk Ticket Analysis

**Built by Samuel Okaitei** · Information Technology, James Madison University

[Email](mailto:okaitesn@dukes.jmu.edu) · [GitHub](https://github.com/Okaiteisn)

A MySQL database and Streamlit dashboard that analyzes IT helpdesk tickets. I built it to practice SQL (JOINs, CTEs, window functions) and to turn ticket data into recommendations. The design is based on my experience as an IT Helpdesk Technician at Mount Aloysius College (Fall 2023 – Spring 2025), where I diagnosed hardware, software, and network issues and managed tickets. Working the helpdesk showed me how much support time goes to routine requests, so I wanted to see what ticket data could reveal about where that time actually goes.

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
- **Password resets are the most common ticket type (29% of all tickets, 438 of 1,500)** and are resolved in under 2 hours on average. A self-service password reset portal could free up technician time for harder problems.
- **Hardware tickets take the longest to resolve (about 58 hours on average)**, roughly 36 times longer than a password reset. Stocking spare parts or loaner devices could reduce downtime.
- **Monday is the busiest day (28% of tickets, 426 of 1,500)**, so staffing could be heavier at the start of the week.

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

## Skills demonstrated
SQL (MySQL), Python, pandas, relational database design, data analysis, data visualization, Streamlit

## Notes
All data is randomly generated. No real tickets or personal information are used.
