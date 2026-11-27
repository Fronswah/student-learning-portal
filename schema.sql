-- Student Learning Portal - PostgreSQL schema (3NF)
-- Run with:  psql -U slp -d student_portal -f schema.sql
-- Author: Francis Patrice Amara | PROG211 Group Project

DROP VIEW  IF EXISTS v_enrollment_details CASCADE;
DROP VIEW  IF EXISTS v_course_summary CASCADE;
DROP TABLE IF EXISTS grade_audit CASCADE;
DROP TABLE IF EXISTS resources CASCADE;
DROP TABLE IF EXISTS assignments CASCADE;
DROP TABLE IF EXISTS enrollments CASCADE;
DROP TABLE IF EXISTS courses CASCADE;
DROP TABLE IF EXISTS instructors CASCADE;
DROP TABLE IF EXISTS students CASCADE;
DROP FUNCTION IF EXISTS log_grade_change() CASCADE;

CREATE TABLE students (
    student_id      SERIAL PRIMARY KEY,
    student_number  VARCHAR(20)  NOT NULL UNIQUE,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    programme       VARCHAR(100) NOT NULL,
    year_of_study   SMALLINT     NOT NULL DEFAULT 1 CHECK (year_of_study BETWEEN 1 AND 6),
    created_at      TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE instructors (
    instructor_id   SERIAL PRIMARY KEY,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    department      VARCHAR(100) NOT NULL,
    created_at      TIMESTAMP    NOT NULL DEFAULT NOW()
);

CREATE TABLE courses (
    course_id       SERIAL PRIMARY KEY,
    code            VARCHAR(20)  NOT NULL UNIQUE,
    title           VARCHAR(120) NOT NULL,
    credits         SMALLINT     NOT NULL CHECK (credits BETWEEN 1 AND 12),
    description     TEXT         NOT NULL DEFAULT '',
    instructor_id   INTEGER      NOT NULL REFERENCES instructors(instructor_id) ON DELETE RESTRICT
);

CREATE TABLE enrollments (
    enrollment_id   SERIAL PRIMARY KEY,
    student_id      INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
    course_id       INTEGER NOT NULL REFERENCES courses(course_id)   ON DELETE CASCADE,
    enrolled_on     DATE    NOT NULL DEFAULT CURRENT_DATE,
    grade           NUMERIC(5,2) CHECK (grade IS NULL OR grade BETWEEN 0 AND 100),
    UNIQUE (student_id, course_id)
);

CREATE TABLE assignments (
    assignment_id   SERIAL PRIMARY KEY,
    course_id       INTEGER NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    title           VARCHAR(120) NOT NULL,
    due_date        DATE    NOT NULL,
    max_score       SMALLINT NOT NULL DEFAULT 100 CHECK (max_score > 0)
);

CREATE TABLE resources (
    resource_id     SERIAL PRIMARY KEY,
    course_id       INTEGER NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    kind            VARCHAR(10) NOT NULL CHECK (kind IN ('video', 'document', 'quiz')),
    title           VARCHAR(120) NOT NULL,
    size_value      INTEGER NOT NULL CHECK (size_value > 0),  -- minutes | pages | questions
    link            VARCHAR(255) NOT NULL DEFAULT ''
);

CREATE TABLE grade_audit (
    audit_id        SERIAL PRIMARY KEY,
    enrollment_id   INTEGER NOT NULL,
    old_grade       NUMERIC(5,2),
    new_grade       NUMERIC(5,2),
    changed_at      TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_enrollments_course   ON enrollments(course_id);
CREATE INDEX idx_enrollments_student  ON enrollments(student_id);
CREATE INDEX idx_assignments_course   ON assignments(course_id);
CREATE INDEX idx_resources_course     ON resources(course_id);

-- Trigger: every grade change is recorded (accountability / "do no harm")
CREATE FUNCTION log_grade_change() RETURNS trigger AS $$
BEGIN
    IF NEW.grade IS DISTINCT FROM OLD.grade THEN
        INSERT INTO grade_audit(enrollment_id, old_grade, new_grade)
        VALUES (OLD.enrollment_id, OLD.grade, NEW.grade);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_grade_audit
AFTER UPDATE OF grade ON enrollments
FOR EACH ROW EXECUTE FUNCTION log_grade_change();

-- Views used by the dashboard
CREATE VIEW v_course_summary AS
SELECT c.course_id, c.code, c.title,
       i.first_name || ' ' || i.last_name        AS instructor,
       COUNT(e.enrollment_id)                    AS students_enrolled,
       ROUND(AVG(e.grade), 1)                    AS average_grade
FROM courses c
JOIN instructors i       ON i.instructor_id = c.instructor_id
LEFT JOIN enrollments e  ON e.course_id = c.course_id
GROUP BY c.course_id, c.code, c.title, i.first_name, i.last_name;

CREATE VIEW v_enrollment_details AS
SELECT e.enrollment_id, s.student_number,
       s.first_name || ' ' || s.last_name AS student,
       c.code, c.title, e.enrolled_on, e.grade
FROM enrollments e
JOIN students s ON s.student_id = e.student_id
JOIN courses  c ON c.course_id  = e.course_id;
