import sqlite3

connection = sqlite3.connect(":memory:")

cursor = connection.cursor()
cursor.execute("PRAGMA foreign_key = ON")

# create students table each will have an Id name and email

students_table = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL
    )
"""

cursor.execute(students_table)

# create courses table with the specific data
courses_table = """
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    instructor TEXT NOT NULL,
    credits INTEGER NOT NULL
)
"""
cursor.execute(courses_table)

# create the Enrollments table. This will be where the joins take place
# take note that the cursor.execute("PRAGMA foreign_key = ON")
# is teh readon that we are able to assign the foreign keys for table reference
enrollments_table = """
CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    grade TEXT,
    FOREIGN KEY (student_id) REFERENCES student(id),
    FOREIGN KEY (course_id) REFERENCES course(id)
)
"""

cursor.execute(enrollments_table)

# add students
student_data = [
    ("Ava Thompson", "ava.thompson@example.com"),
    ("Liam Carter", "liam.carter@example.com"),
    ("Mia Rodriguez", "mia.rodriguez@example.com"),
    ("Noah Bennett", "noah.bennett@example.com"),
    ("Sophia Mitchell", "sophia.mitchell@example.com"),
    ("Ethan Brooks", "ethan.brooks@example.com"),
    ("Isabella Rivera", "isabella.rivera@example.com"),
    ("James Walker", "james.walker@example.com"),
    ("Charlotte Evans", "charlotte.evans@example.com"),
    ("Benjamin Reed", "benjamin.reed@example.com"),
]

# add courses
course_data = [
    ("Introduction to Python", "Dr. Helen Carter", 3),
    ("Database Fundamentals", "Prof. Marcus Lee", 4),
    ("Web Development with Django", "Dr. Nina Patel", 4),
    ("Data Structures", "Prof. Samuel Brooks", 3),
    ("SQL for Beginners", "Dr. Olivia Grant", 3),
    ("APIs with FastAPI", "Prof. Elena Morris", 4),
    ("Object-Oriented Programming", "Dr. Victor Chen", 3),
    ("Data Analysis with Pandas", "Prof. Angela Wright", 4),
    ("Intro to Machine Learning", "Dr. Daniel Kim", 4),
    ("Software Engineering Basics", "Prof. Rachel Adams", 3),
]

# takes the student data and migrates to the database
cursor.executemany(
    """
INSERT OR IGNORE INTO students (name, email) VALUES (?, ?)
""",
    student_data,
)

# takes the data and migrates to the database
cursor.executemany(
    """
INSERT OR IGNORE INTO courses (title, instructor, credits) VALUES (?, ?, ?)
""",
    course_data,
)


enrollment_data = enrollments = [
    (1, 1, "A"),
    (1, 2, "B+"),
    (1, 5, "A-"),
    (2, 1, "B"),
    (2, 3, "A"),
    (2, 6, "B+"),
    (3, 2, "A-"),
    (3, 4, "B"),
    (3, 8, "A"),
    (5, 3, "A"),
    (5, 6, "A-"),
    (5, 10, "B"),
    (6, 4, "B+"),
    (6, 7, "A"),
    (6, 8, "B"),
    (7, 2, "C"),
    (7, 5, "B"),
    (7, 9, "A-"),
    (8, 1, "A"),
    (8, 6, "B+"),
    (8, 10, "A-"),
    (9, 3, "B-"),
    (9, 4, "A"),
    (9, 7, "B+"),
    (10, 2, "A"),
    (10, 8, "B"),
    (10, 9, "A-"),
]

# add enrollments
cursor.executemany(
    """
INSERT OR IGNORE INTO enrollments (student_id, course_id, grade) VALUES (?, ?, ?)
""",
    enrollment_data,
)

connection.commit()
print("\n Student Enrollment INNER JOIN")

# we need to set up a query and with the data we capture through that query
# we can display it with a print call accessing the data in a indexed fashion
# This is yet another cursor execution to be able to select and display data

# this is using the inner join to be able to pool data collectively based off
# of 2 tables but only where specific data persist. What this means in lamens
# terms is that there are tables of data. We want to select data in a specific
# manner. To do so we specify the data we want. name, title, and grade. Those
# all come from different tables. But the final table is linked to the ids of
# the other tables (students amd courses). We ask for the data from the enroll
# -ments because that is where the id indicators are. We then INNER JOIN the
# the students onto the enrollments.student_id where the ids match....?
cursor.execute("""
SELECT s.name, c.title, e.grade
               FROM enrollments e
               INNER JOIN students s ON e.student_id = s.id
               INNER JOIN courses c ON e.course_id = c.id
               ORDER BY s.name, c.title
""")

for row in cursor.fetchall():
    grade = row[2] if row[2] else "Not Graded"
    print(f"Student name: {row[0]:^30} Course: {row[1]:^30}Grade: {grade}")
print("All students with enrollment status (LEFT JOIN)".upper())


# the purpose of the left join here is that even students who have enrolled in
# a course are now going to be able to be displayed. This is where the
# circular diagragram comes into play. This is because the pool we pull from
# students - could have a been entered but not enrolled yet. So this query
# lets us see all enrollments even without classes.
cursor.execute("""
SELECT s.name, c.title, e.grade
               FROM students s
               LEFT JOIN enrollments e ON s.id = e.student_id
               LEFT JOIN courses c ON e.course_id = c.id
               ORDER BY s.name
""")

for row in cursor.fetchall():
    grade = row[2] if row[2] else "Not enrolled."
    course = row[1] if row[1] else "No enrollments."
    # I removed the value of the course for 4 and we have an error I believe
    # becasue of the NULL and the way to handle such a thing is with the use of
    # the conditional statment
    print(f"Student name: {row[0]:^30} Course: {course} Grade: {grade}")

print("Students not enrolled in any course".upper())

cursor.execute("""
SELECT s.name, s.email
               FROM students s
               LEFT JOIN enrollments e ON s.id = e.student_id
               WHERE e.id IS NULL
               ORDER BY s.name

""")

for row in cursor.fetchall():
    print(f"Student name: {row[0]:^30} Email: {row[1]}")

print("Students Per Course".upper())
cursor.execute("""
SELECT c.title, COUNT(e.student_id) as student_count
            FROM courses c
            LEFT JOIN enrollments e ON c.id = e.course_id
            GROUP BY c.id, c.title
            ORDER BY student_count DESC
""")
# the group by and order by here are used as a means to display the information
# in a way that helps us read the output better in the terminal display.
# There is also something to be said for the use of the group by more in depth.
# Upon removing I realized someting was displayed wrong. It only print in the
# terminal Introduction to Python and 27. That clearly isn't right. But if we
# backwards engineer that without looking it up what can we find out? We see
# that 27?..... 1 - 4 5 - 3s and 4 - 2s 4+15+8 = 27 It gave us the total number
# of students and represented it in the Introduction to Python. Why
# Introduction to Python?...... well when we remove the ORDER BY student_count
# DESC It places the Introduction to Python first in the diaplay order. That
# also points to it being first in the INSERT of data for the courses. So that
# means it was slotted first for the table courses when inserted. GROUP BY
# there fore is then taking this information and looping through it. Without
# the group by to distinguish that the courses with the same c.id, c.title
# it aggregates(counts) using COUNT with all colums of the course. Instead of
# grouping them by there colum id and colum title. Once fixed it counts
# correclty becasue internally it now loops in accourdance?
# Also beneficial as to how it will help us with the display on a web page for
# example
for row in cursor.fetchall():
    print(f"{row[0]:^30} {row[1]}\n")
# close out the database after use even though it's just temporary.
connection.close()
