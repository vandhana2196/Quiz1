-- Create DB and tables (run in MySQL Workbench after creating database or modify accordingly)
CREATE DATABASE IF NOT EXISTS quiz_db;
USE quiz_db;

-- primary_skills: one skill per row per resume_id
CREATE TABLE IF NOT EXISTS primary_skills (
  resume_id INT NOT NULL,
  skill VARCHAR(255) NOT NULL,
  PRIMARY KEY (resume_id, skill)
);

-- quiz_output: stores generated quiz questions
CREATE TABLE IF NOT EXISTS quiz_output (
  id INT AUTO_INCREMENT PRIMARY KEY,
  resume_id INT NOT NULL,
  skill VARCHAR(255) NOT NULL,
  question TEXT NOT NULL,
  option_a TEXT NOT NULL,
  option_b TEXT NOT NULL,
  option_c TEXT NOT NULL,
  option_d TEXT NOT NULL,
  correct_answer TEXT NOT NULL,
  difficulty VARCHAR(50) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
SELECT skill FROM primary_skills WHERE resume_id = 1;
describe primary_skills;

ALTER TABLE quiz_output
ADD COLUMN skill VARCHAR(255) AFTER resume_id;

ALTER TABLE quiz_output
DROP COLUMN skill;

ALTER TABLE quiz_output
CHANGE COLUMN topic skill Text;

ALTER TABLE quiz_output
ADD COLUMN difficulty VARCHAR(50) AFTER correct_answer;

describe quiz_output;
select * from quiz_output;
select * from primary_skills;

DELETE FROM quiz_output;
TRUNCATE TABLE quiz_output;

SELECT skill, question 
FROM quiz_output
WHERE resume_id = 2
ORDER BY skill, id;


SELECT question, COUNT(*)
FROM quiz_output
WHERE resume_id = 2
GROUP BY question
HAVING COUNT(*) > 1;

SELECT question FROM quiz_output 
WHERE resume_id = 2 AND skill = 'AWS';
