
DROP DATABASE IF EXISTS helpdesk_db;
CREATE DATABASE helpdesk_db;
USE helpdesk_db;

CREATE TABLE users (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    department  VARCHAR(50)  NOT NULL,
    email       VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE technicians (
    tech_id     INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    specialty   VARCHAR(50)  NOT NULL
);

CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE tickets (
    ticket_id   INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    tech_id     INT NULL,                -- NULL = not yet assigned
    category_id INT NOT NULL,
    priority    ENUM('Low','Medium','High','Critical') NOT NULL,
    status      ENUM('Open','In Progress','Resolved','Closed') NOT NULL,
    created_at  DATETIME NOT NULL,
    resolved_at DATETIME NULL,           -- NULL until the ticket is resolved
    CONSTRAINT fk_tickets_user     FOREIGN KEY (user_id)     REFERENCES users(user_id),
    CONSTRAINT fk_tickets_tech     FOREIGN KEY (tech_id)     REFERENCES technicians(tech_id),
    CONSTRAINT fk_tickets_category FOREIGN KEY (category_id) REFERENCES categories(category_id),
    CONSTRAINT chk_resolved_after_created CHECK (resolved_at IS NULL OR resolved_at >= created_at)
);

-- Indexes on columns we filter and group by most
CREATE INDEX idx_tickets_created  ON tickets(created_at);
CREATE INDEX idx_tickets_status   ON tickets(status);
CREATE INDEX idx_tickets_category ON tickets(category_id);
CREATE INDEX idx_tickets_tech     ON tickets(tech_id);