CREATE DATABASE IF NOT EXISTS employees_db;
USE employees_db;

CREATE TABLE IF NOT EXISTS employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(100) NOT NULL,
    status VARCHAR(50) DEFAULT 'active'
);

INSERT INTO employees (name, role, status) VALUES
    ('Alice Johnson', 'DevOps Engineer', 'active'),
    ('Bob Smith', 'Backend Developer', 'active');
