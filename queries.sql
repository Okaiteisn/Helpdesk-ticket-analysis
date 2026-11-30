-- Helpdesk Ticket Database: analysis queries (MySQL 8.0+)
-- Run schema.sql, then seed_data.sql, then try these one at a time.
-- In MySQL Workbench: click inside ONE query, then press Ctrl+Enter (Cmd+Enter on Mac)
-- to run just that statement.

USE helpdesk_db;

-- Q1. Average resolution time (hours) per category
-- Skills: JOIN, GROUP BY, AVG, TIMESTAMPDIFF, WHERE to skip unresolved tickets
SELECT c.name AS category,
       COUNT(*) AS resolved_tickets,
       ROUND(AVG(TIMESTAMPDIFF(MINUTE, t.created_at, t.resolved_at)) / 60, 1) AS avg_hours_to_resolve
FROM tickets t
JOIN categories c ON c.category_id = t.category_id
WHERE t.resolved_at IS NOT NULL
GROUP BY c.name
ORDER BY avg_hours_to_resolve DESC;

-- Q2. Which technician resolves the most tickets (and how fast)?
SELECT te.name AS technician,
       COUNT(*) AS tickets_resolved,
       ROUND(AVG(TIMESTAMPDIFF(MINUTE, t.created_at, t.resolved_at)) / 60, 1) AS avg_hours
FROM tickets t
JOIN technicians te ON te.tech_id = t.tech_id
WHERE t.resolved_at IS NOT NULL
GROUP BY te.tech_id, te.name
ORDER BY tickets_resolved DESC;

-- Q3. Busiest day of the week
-- DAYOFWEEK: 1 = Sunday ... 7 = Saturday (used only to sort Mon-Sun properly)
SELECT DAYNAME(created_at) AS weekday,
       COUNT(*) AS tickets
FROM tickets
GROUP BY DAYNAME(created_at), DAYOFWEEK(created_at)
ORDER BY tickets DESC;

-- Q4. Tickets per month
SELECT DATE_FORMAT(created_at, '%Y-%m') AS month,
       COUNT(*) AS tickets
FROM tickets
GROUP BY DATE_FORMAT(created_at, '%Y-%m')
ORDER BY month;

-- Q5. Top 5 users by ticket count, with their most common problem
-- Skills: CTE, window function (ROW_NUMBER), multiple JOINs
WITH user_cat AS (
    SELECT t.user_id,
           c.name AS category,
           COUNT(*) AS cat_tickets,
           ROW_NUMBER() OVER (PARTITION BY t.user_id ORDER BY COUNT(*) DESC) AS rn
    FROM tickets t
    JOIN categories c ON c.category_id = t.category_id
    GROUP BY t.user_id, c.name
),
user_totals AS (
    SELECT user_id, COUNT(*) AS total_tickets
    FROM tickets
    GROUP BY user_id
)
SELECT u.name, u.department, ut.total_tickets, uc.category AS most_common_issue
FROM user_totals ut
JOIN users u      ON u.user_id = ut.user_id
JOIN user_cat uc  ON uc.user_id = ut.user_id AND uc.rn = 1
ORDER BY ut.total_tickets DESC
LIMIT 5;

-- Q6. Tickets still open or in progress, oldest first
-- Skills: DATEDIFF, filtering by status, LEFT JOIN (some tickets have no technician)
SELECT t.ticket_id,
       u.name  AS requester,
       c.name  AS category,
       t.priority,
       t.status,
       COALESCE(te.name, 'Unassigned') AS technician,
       DATEDIFF(NOW(), t.created_at) AS days_open
FROM tickets t
JOIN users u        ON u.user_id = t.user_id
JOIN categories c   ON c.category_id = t.category_id
LEFT JOIN technicians te ON te.tech_id = t.tech_id
WHERE t.status IN ('Open', 'In Progress')
ORDER BY days_open DESC;

-- Q7. Tickets resolved slower than 24 hours, by priority
-- Skills: HAVING-style thinking with conditional aggregation
SELECT priority,
       COUNT(*) AS resolved_tickets,
       SUM(TIMESTAMPDIFF(HOUR, created_at, resolved_at) > 24) AS over_24h,
       ROUND(100 * SUM(TIMESTAMPDIFF(HOUR, created_at, resolved_at) > 24) / COUNT(*), 1) AS pct_over_24h
FROM tickets
WHERE resolved_at IS NOT NULL
GROUP BY priority
ORDER BY FIELD(priority, 'Critical', 'High', 'Medium', 'Low');

-- Q8. Percent of tickets by priority
-- Skills: subquery in SELECT
SELECT priority,
       COUNT(*) AS tickets,
       ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM tickets), 1) AS pct_of_total
FROM tickets
GROUP BY priority
ORDER BY FIELD(priority, 'Critical', 'High', 'Medium', 'Low');

-- Q9. Month-over-month change in ticket volume
-- Skills: CTE + LAG window function
WITH monthly AS (
    SELECT DATE_FORMAT(created_at, '%Y-%m') AS month,
           COUNT(*) AS tickets
    FROM tickets
    GROUP BY DATE_FORMAT(created_at, '%Y-%m')
)
SELECT month,
       tickets,
       LAG(tickets) OVER (ORDER BY month) AS prev_month,
       ROUND(100 * (tickets - LAG(tickets) OVER (ORDER BY month))
             / LAG(tickets) OVER (ORDER BY month), 1) AS pct_change
FROM monthly
ORDER BY month;

-- Q10. Which department generates the most tickets, and what is their top category?
-- Skills: CTE, ROW_NUMBER, JOINs across 3 tables
WITH dept_cat AS (
    SELECT u.department,
           c.name AS category,
           COUNT(*) AS cat_tickets,
           ROW_NUMBER() OVER (PARTITION BY u.department ORDER BY COUNT(*) DESC) AS rn
    FROM tickets t
    JOIN users u      ON u.user_id = t.user_id
    JOIN categories c ON c.category_id = t.category_id
    GROUP BY u.department, c.name
),
dept_total AS (
    SELECT u.department, COUNT(*) AS total_tickets
    FROM tickets t
    JOIN users u ON u.user_id = t.user_id
    GROUP BY u.department
)
SELECT dt.department, dt.total_tickets, dc.category AS top_category, dc.cat_tickets
FROM dept_total dt
JOIN dept_cat dc ON dc.department = dt.department AND dc.rn = 1
ORDER BY dt.total_tickets DESC;

-- BONUS: what share of all tickets are password resets?
-- (This is the kind of finding you can put in your README as a recommendation:
--  "A self-service password reset portal could cut helpdesk volume by X%.")
SELECT ROUND(100 * SUM(c.name = 'Password Reset') / COUNT(*), 1) AS pct_password_resets
FROM tickets t
JOIN categories c ON c.category_id = t.category_id;