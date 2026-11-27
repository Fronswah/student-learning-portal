-- Optional sample data so the GUI is not empty on first run
INSERT INTO instructors(first_name,last_name,email,department) VALUES
 ('Amandus','Coker','a.coker@example.edu','Information and Communication Technology'),
 ('Alusine','Jalloh','a.jalloh@example.edu','Information and Communication Technology'),
 ('Mariama','Kamara','m.kamara@example.edu','Mathematics');
INSERT INTO students(student_number,first_name,last_name,email,programme,year_of_study) VALUES
 ('BICT001','Francis','Amara','francis.sample@example.com','BICT',1),
 ('BICT002','Aminata','Sesay','aminata.sample@example.com','BICT',1),
 ('BICT003','Mohamed','Bangura','mohamed.sample@example.com','BICT',1),
 ('BICT004','Fatmata','Conteh','fatmata.sample@example.com','BICT',2);
INSERT INTO courses(code,title,credits,description,instructor_id) VALUES
 ('PROG211','Object-Oriented Programming 1',4,'Classes, inheritance, polymorphism and GUI development in Python.',1),
 ('DCOMP337','Database Design & Management 2',4,'Relational design, normalisation and PostgreSQL.',2),
 ('MATH108','Computerised Mathematics',3,'Mathematics for computing.',3);
INSERT INTO enrollments(student_id,course_id,grade) VALUES
 (1,1,88.5),(1,2,92),(2,1,76),(2,3,81.5),(3,1,64),(3,2,70),(4,2,95),(4,3,58);
INSERT INTO assignments(course_id,title,due_date,max_score) VALUES
 (1,'OOP Group Project','2027-01-15',100),
 (2,'ER Diagram & Normalisation','2026-11-30',100),
 (3,'Problem Set 1','2026-12-10',50);
INSERT INTO resources(course_id,kind,title,size_value,link) VALUES
 (1,'video','Intro to Classes and Objects',25,'https://example.org/oop-intro'),
 (1,'document','Inheritance and Polymorphism Notes',18,'https://example.org/oop-notes'),
 (1,'quiz','OOP Basics Quiz',10,''),
 (2,'video','Normalisation Walkthrough',30,'https://example.org/normalisation');
