Complaint-QA System
?? Overview

Complaint-QA is a Python-based project that ingests complaint records from Excel into a MySQL database, performs data analysis, and allows users to query issues directly from the terminal.

The system is designed to streamline complaint management by:

Collecting structured complaints from Excel files.

Storing them in a relational database for persistence and retrieval.

Allowing flexible search over Issue and Comment fields using SQL queries.

Supporting both keyword search (LIKE) and full-text search (MySQL MATCH...AGAINST).

This enables engineers and operators to quickly find past complaints, identify patterns, and retrieve solutions efficiently.

?? Features

Excel ? MySQL ingestion via src/ingest/load_excel.py.

Configurable database connection using src/utils/config.py.

Modular architecture (ingest, qa, search, nlp) for future expansion.

Query interface that allows searching by plant name, issue keywords, or comments.

Full-text search support for scalable, fast complaint lookup.

??? Technologies Used

Python 3.10+ ? Core programming language.

PyCharm ? Development environment.

MySQL 8.x ? Database for complaint storage & search.

Pandas ? For reading Excel complaint sheets.

Dapper-like custom SQL helpers (via db.py) for executing SQL queries.

SQL (MySQL) ? For search, filtering, and reporting.

??? Project Structure
complaint-qa/
¦-- data/                  # Raw complaint Excel files
¦-- src/
¦   +-- ingest/            # Excel ingestion (load_excel.py)
¦   +-- qa/                # Query/Answer logic
¦   +-- search/            # Search functions (LIKE, FULLTEXT)
¦   +-- utils/             # Config & database connection
¦   +-- main.py            # Entry point (future CLI/terminal queries)
¦-- requirements.txt       # Python dependencies

? Installation & Setup

Clone repository

git clone https://github.com/yourusername/complaint-qa.git
cd complaint-qa


Create virtual environment

python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows


Install dependencies

pip install -r requirements.txt


Set up MySQL database

CREATE DATABASE complaintdb;
USE complaintdb;

CREATE TABLE plants (
  id INT AUTO_INCREMENT PRIMARY KEY,
  plant_code VARCHAR(50),
  plant_name VARCHAR(255)
);

CREATE TABLE complaints (
  id INT AUTO_INCREMENT PRIMARY KEY,
  plant_id INT,
  issue TEXT,
  comment TEXT,
  FOREIGN KEY (plant_id) REFERENCES plants(id)
);

?? Load Complaints from Excel

Place your Excel file inside the data/ folder, then run:

python -m src.ingest.load_excel


This script will parse the Excel sheet and insert rows into the complaints table.

?? Querying the Complaints

Examples:

Find latest complaints for a plant:
SELECT c.id, p.plant_name, c.issue, c.comment
FROM complaints c
JOIN plants p ON c.plant_id = p.id
WHERE p.plant_name = 'Bhopal'
ORDER BY c.id DESC
LIMIT 5;

Search both Issue and Comment:
SELECT c.id, p.plant_name, c.issue, c.comment
FROM complaints c
JOIN plants p ON p.id=c.plant_id
WHERE (c.issue LIKE '%unable%' AND c.issue LIKE '%ping%')
   OR (c.comment LIKE '%unable%' AND c.comment LIKE '%ping%');

Fulltext search (faster for big data):
ALTER TABLE complaints
  ADD FULLTEXT ft_issue(issue),
  ADD FULLTEXT ft_comment(comment);

SELECT c.id, p.plant_name, c.issue, c.comment,
       MATCH(c.issue, c.comment) AGAINST ('+unable +ping' IN BOOLEAN MODE) AS score
FROM complaints c
JOIN plants p ON p.id = c.plant_id
WHERE MATCH(c.issue, c.comment) AGAINST ('+unable +ping' IN BOOLEAN MODE)
ORDER BY score DESC
LIMIT 5;

? Problem Solved

Manual complaint records are often stuck in Excel files ? now stored in MySQL.

Engineers need quick search over past issues ? now supported with LIKE & FULLTEXT search.

Comment column provides ready solutions, enabling a Q&A style retrieval system.

Foundation for future AI/NLP-powered complaint search and automated suggestions.
