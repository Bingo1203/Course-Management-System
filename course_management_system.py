import sys
import getpass
import mysql.connector
import csv
from datetime import datetime

def connect_db(host, user, password, database):
    conn = mysql.connector.connect(host=host, user=user, password=password, database=database)
    return conn

def init_db(conn):
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS students (id INT AUTO_INCREMENT PRIMARY KEY, roll VARCHAR(50) UNIQUE, name VARCHAR(255), email VARCHAR(255), phone VARCHAR(50), year INT)")
    cur.execute("CREATE TABLE IF NOT EXISTS instructors (id INT AUTO_INCREMENT PRIMARY KEY, emp_id VARCHAR(50) UNIQUE, name VARCHAR(255), email VARCHAR(255), phone VARCHAR(50), department VARCHAR(100))")
    cur.execute("CREATE TABLE IF NOT EXISTS courses (id INT AUTO_INCREMENT PRIMARY KEY, code VARCHAR(50) UNIQUE, title VARCHAR(255), credits INT, department VARCHAR(100))")
    cur.execute("CREATE TABLE IF NOT EXISTS enrollments (id INT AUTO_INCREMENT PRIMARY KEY, student_id INT, course_id INT, semester VARCHAR(50), grade VARCHAR(5), UNIQUE(student_id, course_id, semester), FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE, FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE)")
    cur.execute("CREATE TABLE IF NOT EXISTS assignments (id INT AUTO_INCREMENT PRIMARY KEY, instructor_id INT, course_id INT, semester VARCHAR(50), UNIQUE(instructor_id, course_id, semester), FOREIGN KEY(instructor_id) REFERENCES instructors(id) ON DELETE CASCADE, FOREIGN KEY(course_id) REFERENCES courses(id) ON DELETE CASCADE)")
    conn.commit()
    cur.close()

def create_student(conn):
    roll = input("Roll: ").strip()
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()
    year = input("Year (numeric): ").strip()
    cur = conn.cursor()
    cur.execute("INSERT INTO students (roll,name,email,phone,year) VALUES (%s,%s,%s,%s,%s)", (roll,name,email,phone,year))
    conn.commit()
    cur.close()
    print("Student created")

def create_instructor(conn):
    emp_id = input("Employee ID: ").strip()
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()
    dept = input("Department: ").strip()
    cur = conn.cursor()
    cur.execute("INSERT INTO instructors (emp_id,name,email,phone,department) VALUES (%s,%s,%s,%s,%s)", (emp_id,name,email,phone,dept))
    conn.commit()
    cur.close()
    print("Instructor created")

def create_course(conn):
    code = input("Course Code: ").strip()
    title = input("Title: ").strip()
    credits = input("Credits: ").strip()
    dept = input("Department: ").strip()
    cur = conn.cursor()
    cur.execute("INSERT INTO courses (code,title,credits,department) VALUES (%s,%s,%s,%s)", (code,title,credits,dept))
    conn.commit()
    cur.close()
    print("Course created")

def enroll_student(conn):
    roll = input("Student Roll: ").strip()
    course_code = input("Course Code: ").strip()
    semester = input("Semester: ").strip()
    cur = conn.cursor()
    cur.execute("SELECT id FROM students WHERE roll=%s", (roll,))
    s = cur.fetchone()
    if not s:
        print("Student not found")
        cur.close()
        return
    cur.execute("SELECT id FROM courses WHERE code=%s", (course_code,))
    c = cur.fetchone()
    if not c:
        print("Course not found")
        cur.close()
        return
    try:
        cur.execute("INSERT INTO enrollments (student_id,course_id,semester,grade) VALUES (%s,%s,%s,%s)", (s[0],c[0],semester,None))
        conn.commit()
        print("Enrolled")
    except mysql.connector.Error as e:
        print("Error:", e)
    cur.close()

def assign_instructor(conn):
    emp_id = input("Instructor Employee ID: ").strip()
    course_code = input("Course Code: ").strip()
    semester = input("Semester: ").strip()
    cur = conn.cursor()
    cur.execute("SELECT id FROM instructors WHERE emp_id=%s", (emp_id,))
    ins = cur.fetchone()
    if not ins:
        print("Instructor not found")
        cur.close()
        return
    cur.execute("SELECT id FROM courses WHERE code=%s", (course_code,))
    c = cur.fetchone()
    if not c:
        print("Course not found")
        cur.close()
        return
    try:
        cur.execute("INSERT INTO assignments (instructor_id,course_id,semester) VALUES (%s,%s,%s)", (ins[0],c[0],semester))
        conn.commit()
        print("Assigned")
    except mysql.connector.Error as e:
        print("Error:", e)
    cur.close()

def list_students(conn):
    cur = conn.cursor()
    cur.execute("SELECT id,roll,name,email,phone,year FROM students ORDER BY id")
    rows = cur.fetchall()
    print_table(["ID","Roll","Name","Email","Phone","Year"], rows)
    cur.close()

def list_instructors(conn):
    cur = conn.cursor()
    cur.execute("SELECT id,emp_id,name,email,phone,department FROM instructors ORDER BY id")
    rows = cur.fetchall()
    print_table(["ID","EmpID","Name","Email","Phone","Dept"], rows)
    cur.close()

def list_courses(conn):
    cur = conn.cursor()
    cur.execute("SELECT id,code,title,credits,department FROM courses ORDER BY id")
    rows = cur.fetchall()
    print_table(["ID","Code","Title","Credits","Dept"], rows)
    cur.close()

def list_enrollments(conn):
    cur = conn.cursor()
    cur.execute("SELECT e.id,s.roll,c.code,e.semester,e.grade FROM enrollments e JOIN students s ON e.student_id=s.id JOIN courses c ON e.course_id=c.id ORDER BY e.id")
    rows = cur.fetchall()
    print_table(["ID","Student","Course","Semester","Grade"], rows)
    cur.close()

def print_table(headers, rows):
    col_widths = [len(h) for h in headers]
    for r in rows:
        for i,v in enumerate(r):
            vs = "" if v is None else str(v)
            if len(vs) > col_widths[i]:
                col_widths[i] = len(vs)
    sep = " | "
    header_line = sep.join(h.ljust(col_widths[i]) for i,h in enumerate(headers))
    print(header_line)
    print("-" * len(header_line))
    for r in rows:
        print(sep.join(("" if v is None else str(v)).ljust(col_widths[i]) for i,v in enumerate(r)))

def update_student(conn):
    roll = input("Roll of student to update: ").strip()
    cur = conn.cursor()
    cur.execute("SELECT id,roll,name,email,phone,year FROM students WHERE roll=%s", (roll,))
    s = cur.fetchone()
    if not s:
        print("Not found")
        cur.close()
        return
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()
    year = input("Year: ").strip()
    cur.execute("UPDATE students SET name=%s,email=%s,phone=%s,year=%s WHERE roll=%s", (name,email,phone,year,roll))
    conn.commit()
    cur.close()
    print("Updated")

def update_instructor(conn):
    emp = input("Employee ID to update: ").strip()
    cur = conn.cursor()
    cur.execute("SELECT id,emp_id,name,email,phone,department FROM instructors WHERE emp_id=%s", (emp,))
    s = cur.fetchone()
    if not s:
        print("Not found")
        cur.close()
        return
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()
    dept = input("Department: ").strip()
    cur.execute("UPDATE instructors SET name=%s,email=%s,phone=%s,department=%s WHERE emp_id=%s", (name,email,phone,dept,emp))
    conn.commit()
    cur.close()
    print("Updated")

def update_course(conn):
    code = input("Course Code to update: ").strip()
    cur = conn.cursor()
    cur.execute("SELECT id,code,title,credits,department FROM courses WHERE code=%s", (code,))
    s = cur.fetchone()
    if not s:
        print("Not found")
        cur.close()
        return
    title = input("Title: ").strip()
    credits = input("Credits: ").strip()
    dept = input("Department: ").strip()
    cur.execute("UPDATE courses SET title=%s,credits=%s,department=%s WHERE code=%s", (title,credits,dept,code))
    conn.commit()
    cur.close()
    print("Updated")

def remove_student(conn):
    roll = input("Roll to remove: ").strip()
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE roll=%s", (roll,))
    conn.commit()
    cur.close()
    print("Removed if existed")

def remove_instructor(conn):
    emp = input("Employee ID to remove: ").strip()
    cur = conn.cursor()
    cur.execute("DELETE FROM instructors WHERE emp_id=%s", (emp,))
    conn.commit()
    cur.close()
    print("Removed if existed")

def remove_course(conn):
    code = input("Course Code to remove: ").strip()
    cur = conn.cursor()
    cur.execute("DELETE FROM courses WHERE code=%s", (code,))
    conn.commit()
    cur.close()
    print("Removed if existed")

def record_grade(conn):
    roll = input("Student Roll: ").strip()
    course_code = input("Course Code: ").strip()
    semester = input("Semester: ").strip()
    grade = input("Grade (e.g. A, B+, 9.0): ").strip()
    cur = conn.cursor()
    cur.execute("SELECT s.id,c.id FROM students s JOIN courses c ON 1=1 WHERE s.roll=%s AND c.code=%s", (roll,course_code))
    pair = cur.fetchone()
    if not pair:
        print("Student or course not found")
        cur.close()
        return
    cur.execute("UPDATE enrollments SET grade=%s WHERE student_id=%s AND course_id=%s AND semester=%s", (grade,pair[0],pair[1],semester))
    conn.commit()
    cur.close()
    print("Grade recorded")

def student_transcript(conn):
    roll = input("Student Roll: ").strip()
    cur = conn.cursor()
    cur.execute("SELECT s.name,e.semester,c.code,c.title,e.grade FROM enrollments e JOIN students s ON e.student_id=s.id JOIN courses c ON e.course_id=c.id WHERE s.roll=%s ORDER BY e.semester", (roll,))
    rows = cur.fetchall()
    print_table(["Name/Semester","Semester","Course","Title","Grade"], rows)
    cur.close()

def course_roster(conn):
    code = input("Course Code: ").strip()
    cur = conn.cursor()
    cur.execute("SELECT c.title,e.semester,s.roll,s.name,e.grade FROM enrollments e JOIN courses c ON e.course_id=c.id JOIN students s ON e.student_id=s.id WHERE c.code=%s ORDER BY e.semester", (code,))
    rows = cur.fetchall()
    print_table(["Course","Semester","StudentRoll","StudentName","Grade"], rows)
    cur.close()

def export_csv(conn):
    which = input("Export which table? (students/instructors/courses/enrollments/assignments): ").strip().lower()
    cur = conn.cursor()
    if which == "students":
        cur.execute("SELECT id,roll,name,email,phone,year FROM students")
        rows = cur.fetchall()
        headers = ["id","roll","name","email","phone","year"]
    elif which == "instructors":
        cur.execute("SELECT id,emp_id,name,email,phone,department FROM instructors")
        rows = cur.fetchall()
        headers = ["id","emp_id","name","email","phone","department"]
    elif which == "courses":
        cur.execute("SELECT id,code,title,credits,department FROM courses")
        rows = cur.fetchall()
        headers = ["id","code","title","credits","department"]
    elif which == "enrollments":
        cur.execute("SELECT e.id,s.roll,c.code,e.semester,e.grade FROM enrollments e JOIN students s ON e.student_id=s.id JOIN courses c ON e.course_id=c.id")
        rows = cur.fetchall()
        headers = ["id","student_roll","course_code","semester","grade"]
    elif which == "assignments":
        cur.execute("SELECT a.id,i.emp_id,c.code,a.semester FROM assignments a JOIN instructors i ON a.instructor_id=i.id JOIN courses c ON a.course_id=c.id")
        rows = cur.fetchall()
        headers = ["id","instructor_emp_id","course_code","semester"]
    else:
        print("Unknown")
        cur.close()
        return
    fname = f"{which}_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
    with open(fname,"w",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for r in rows:
            writer.writerow(r)
    cur.close()
    print("Exported to", fname)

def search_courses(conn):
    term = input("Search term (code/title/department): ").strip()
    cur = conn.cursor()
    like = f"%{term}%"
    cur.execute("SELECT id,code,title,credits,department FROM courses WHERE code LIKE %s OR title LIKE %s OR department LIKE %s", (like,like,like))
    rows = cur.fetchall()
    print_table(["ID","Code","Title","Credits","Dept"], rows)
    cur.close()

def statistics(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM students")
    students = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM instructors")
    instructors = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM courses")
    courses = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM enrollments")
    enrollments = cur.fetchone()[0]
    print("Students:", students)
    print("Instructors:", instructors)
    print("Courses:", courses)
    print("Enrollments:", enrollments)
    cur.close()

def main_menu(conn):
    ops = {
        "1": ("Create student", create_student),
        "2": ("Create instructor", create_instructor),
        "3": ("Create course", create_course),
        "4": ("Enroll student", enroll_student),
        "5": ("Assign instructor", assign_instructor),
        "6": ("List students", list_students),
        "7": ("List instructors", list_instructors),
        "8": ("List courses", list_courses),
        "9": ("List enrollments", list_enrollments),
        "10": ("Update student", update_student),
        "11": ("Update instructor", update_instructor),
        "12": ("Update course", update_course),
        "13": ("Remove student", remove_student),
        "14": ("Remove instructor", remove_instructor),
        "15": ("Remove course", remove_course),
        "16": ("Record grade", record_grade),
        "17": ("Student transcript", student_transcript),
        "18": ("Course roster", course_roster),
        "19": ("Export CSV", export_csv),
        "20": ("Search courses", search_courses),
        "21": ("Statistics", statistics),
        "0": ("Exit", None)
    }
    while True:
        for k,v in ops.items():
            print(k, "-", v[0])
        choice = input("Choice: ").strip()
        if choice == "0":
            break
        action = ops.get(choice)
        if not action:
            print("Invalid")
            continue
        action[1](conn)

if __name__ == "__main__":
    host = input("MySQL Host (default localhost): ").strip() or "localhost"
    user = input("MySQL User (default root): ").strip() or "root"
    password = getpass.getpass("MySQL Password: ")
    database = input("Database name to use/create: ").strip() or "college_db"
    try:
        tmp = mysql.connector.connect(host=host, user=user, password=password)
        tmp_cursor = tmp.cursor()
        tmp_cursor.execute("CREATE DATABASE IF NOT EXISTS "+database)
        tmp.close()
    except Exception as e:
        print("Could not connect/create database:", e)
        sys.exit(1)
    conn = connect_db(host,user,password,database)
    init_db(conn)
    try:
        main_menu(conn)
    finally:
        conn.close()
