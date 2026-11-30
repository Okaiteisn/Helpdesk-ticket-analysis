"""
Generates realistic fake data for the helpdesk database.

Usage:
    python generate_data.py

Output: seed_data.sql  (run it in MySQL Workbench AFTER schema.sql)

Change NUM_TICKETS or SEED below if you want different data.
A fixed SEED means you get the same data every run (good for reproducible results).
"""

import random
from datetime import datetime, timedelta

SEED = 42
NUM_USERS = 50
NUM_TICKETS = 1500
START_DATE = datetime(2025, 12, 1)
END_DATE = datetime(2026, 11, 25)

random.seed(SEED)

FIRST_NAMES = [
    "Ama", "Kwame", "Efua", "Kofi", "Abena", "Yaw", "Akosua", "Kojo", "Maria", "James",
    "Sarah", "Michael", "Emily", "David", "Jessica", "Daniel", "Olivia", "Matthew", "Sophia",
    "Andrew", "Grace", "Joshua", "Hannah", "Ryan", "Lauren", "Tyler", "Nicole", "Brandon",
    "Priya", "Wei", "Carlos", "Fatima", "Liam", "Chloe", "Noah", "Isabella", "Ethan", "Mia",
]
LAST_NAMES = [
    "Mensah", "Owusu", "Asante", "Boateng", "Addo", "Smith", "Johnson", "Williams", "Brown",
    "Jones", "Garcia", "Miller", "Davis", "Martinez", "Wilson", "Anderson", "Taylor", "Thomas",
    "Moore", "Jackson", "Lee", "Patel", "Nguyen", "Kim", "Clark", "Lewis", "Walker", "Hall",
]
DEPARTMENTS = ["Admissions", "Finance", "Library", "Nursing", "Athletics",
               "Student Affairs", "Biology", "Business", "Facilities", "Registrar"]

# (name, weight): password resets are the most common ticket type
CATEGORIES = [
    ("Password Reset", 30),
    ("Software", 22),
    ("Network/Wi-Fi", 16),
    ("Hardware", 12),
    ("Email/Account", 12),
    ("Printer", 8),
]
# Typical resolution time in hours (min, max) by category
RESOLUTION_HOURS = {
    "Password Reset": (0.2, 3),
    "Software": (1, 30),
    "Network/Wi-Fi": (1, 36),
    "Hardware": (6, 96),
    "Email/Account": (0.5, 12),
    "Printer": (0.5, 20),
}
# Technician name, specialty, speed factor (lower = faster)
TECHNICIANS = [
    ("Alex Rivera", "Network/Wi-Fi", 0.8),
    ("Jordan Lee", "Hardware", 1.1),
    ("Casey Morgan", "Software", 0.9),
    ("Taylor Brooks", "Email/Account", 1.0),
    ("Sam Patel", "Software", 1.3),
]
PRIORITIES = [("Low", 30), ("Medium", 45), ("High", 20), ("Critical", 5)]
PRIORITY_SPEED = {"Low": 1.4, "Medium": 1.0, "High": 0.7, "Critical": 0.4}

# Weekday weights: Monday is busiest, weekends are quiet
WEEKDAY_WEIGHTS = [1.6, 1.2, 1.1, 1.0, 0.9, 0.15, 0.1]  # Mon..Sun


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "''")


def weighted(pairs):
    items, weights = zip(*pairs)
    return random.choices(items, weights=weights, k=1)[0]


def random_created_at() -> datetime:
    """Pick a date (weighted by weekday), then a time during working hours."""
    total_days = (END_DATE - START_DATE).days
    while True:
        day = START_DATE + timedelta(days=random.randint(0, total_days))
        if random.random() < WEEKDAY_WEIGHTS[day.weekday()] / max(WEEKDAY_WEIGHTS):
            break
    hour = random.choices(range(8, 18), weights=[3, 5, 5, 4, 3, 4, 5, 4, 3, 2])[0]
    return day.replace(hour=hour, minute=random.randint(0, 59), second=random.randint(0, 59))


def main():
    lines = ["USE helpdesk_db;", ""]

    # --- categories ---
    cat_ids = {name: i + 1 for i, (name, _) in enumerate(CATEGORIES)}
    values = ",\n".join(f"  ('{esc(n)}')" for n, _ in CATEGORIES)
    lines.append(f"INSERT INTO categories (name) VALUES\n{values};\n")

    # --- technicians ---
    values = ",\n".join(f"  ('{esc(n)}', '{esc(s)}')" for n, s, _ in TECHNICIANS)
    lines.append(f"INSERT INTO technicians (name, specialty) VALUES\n{values};\n")

    # --- users ---
    used_names, users = set(), []
    while len(users) < NUM_USERS:
        first, last = random.choice(FIRST_NAMES), random.choice(LAST_NAMES)
        if (first, last) in used_names:
            continue
        used_names.add((first, last))
        email = f"{first}.{last}@example.edu".lower()
        users.append((f"{first} {last}", random.choice(DEPARTMENTS), email))
    values = ",\n".join(f"  ('{esc(n)}', '{esc(d)}', '{esc(e)}')" for n, d, e in users)
    lines.append(f"INSERT INTO users (name, department, email) VALUES\n{values};\n")

    # Some users are "repeat reporters" (they file many more tickets)
    user_weights = [random.choice([1, 1, 1, 2, 3, 6]) for _ in range(NUM_USERS)]

    # --- tickets ---
    tickets = []
    for _ in range(NUM_TICKETS):
        user_id = random.choices(range(1, NUM_USERS + 1), weights=user_weights)[0]
        cat_name = weighted(CATEGORIES)
        category_id = cat_ids[cat_name]
        priority = weighted(PRIORITIES)
        created = random_created_at()

        # Prefer a technician whose specialty matches (60% of the time)
        matching = [i for i, t in enumerate(TECHNICIANS) if t[1] == cat_name]
        if matching and random.random() < 0.6:
            tech_idx = random.choice(matching)
        else:
            tech_idx = random.randrange(len(TECHNICIANS))
        tech_id, speed = tech_idx + 1, TECHNICIANS[tech_idx][2]

        # Status: recent tickets are more likely to still be open
        age_days = (END_DATE - created).days
        open_chance = 0.65 if age_days < 3 else 0.03
        r = random.random()
        if r < open_chance:
            status = random.choice(["Open", "In Progress"])
        else:
            status = random.choice(["Resolved", "Closed"])

        if status in ("Resolved", "Closed"):
            lo, hi = RESOLUTION_HOURS[cat_name]
            hours = random.uniform(lo, hi) * speed * PRIORITY_SPEED[priority]
            resolved = created + timedelta(hours=max(hours, 0.1))
            resolved_sql = f"'{resolved:%Y-%m-%d %H:%M:%S}'"
        else:
            resolved_sql = "NULL"
            if status == "Open" and random.random() < 0.4:
                tech_id = None  # unassigned

        tech_sql = "NULL" if tech_id is None else str(tech_id)
        tickets.append(
            f"  ({user_id}, {tech_sql}, {category_id}, '{priority}', '{status}', "
            f"'{created:%Y-%m-%d %H:%M:%S}', {resolved_sql})"
        )

    # Insert in chunks of 250 rows
    for i in range(0, len(tickets), 250):
        chunk = ",\n".join(tickets[i:i + 250])
        lines.append(
            "INSERT INTO tickets (user_id, tech_id, category_id, priority, status, "
            f"created_at, resolved_at) VALUES\n{chunk};\n"
        )

    with open("seed_data.sql", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Wrote seed_data.sql: {NUM_USERS} users, {len(TECHNICIANS)} technicians, "
          f"{len(CATEGORIES)} categories, {NUM_TICKETS} tickets")


if __name__ == "__main__":
    main()