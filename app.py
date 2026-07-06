from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# -----------------------------
# Create Users Table
# -----------------------------
def create_users_table():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT,
        email TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()


# -----------------------------
# Create Students Table
# -----------------------------
def create_students_table():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        course TEXT,
        age INTEGER
    )
    """)

    conn.commit()
    conn.close()


create_users_table()
create_students_table()


# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def home():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Users
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    # Total Courses
    cursor.execute("SELECT COUNT(DISTINCT course) FROM students")
    total_courses = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        username="Guest",
        total_students=total_students,
        total_users=total_users,
        total_courses=total_courses
    )


# -----------------------------
# Login
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE fullname=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            return render_template("index.html", username=username)

        return """
        <h2>Invalid Username or Password</h2>
        <a href="/login">Try Again</a>
        """

    return render_template("login.html")


# -----------------------------
# Register
# -----------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users(fullname,email,password) VALUES(?,?,?)",
            (fullname, email, password)
        )

        conn.commit()
        conn.close()

        return """
        <h2>Registration Successful!</h2>
        <a href="/login">Click Here to Login</a>
        """

    return render_template("register.html")
# -----------------------------
# Add Student
# -----------------------------
@app.route("/add-student", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        course = request.form["course"]
        age = request.form["age"]

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO students(name, course, age) VALUES (?, ?, ?)",
            (name, course, age)
        )

        conn.commit()
        conn.close()

        return """
        <h2>Student Added Successfully!</h2>
        <a href="/students">View Students</a><br><br>
        <a href="/add-student">Add Another Student</a><br><br>
        <a href="/">Home</a>
        """

    return render_template("add_student.html")


# -----------------------------
# View Students
# -----------------------------
@app.route("/students")
def students():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()

    return render_template("view_students.html", students=students)


# -----------------------------
# Edit Student
# -----------------------------
@app.route("/edit-student/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        course = request.form["course"]
        age = request.form["age"]

        cursor.execute(
            "UPDATE students SET name=?, course=?, age=? WHERE id=?",
            (name, course, age, id)
        )

        conn.commit()
        conn.close()

        return """
        <h2>Student Updated Successfully!</h2>
        <a href="/students">Back to Student List</a>
        """

    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()

    conn.close()

    return render_template("edit_student.html", student=student)


# -----------------------------
# Delete Student
# -----------------------------
@app.route("/delete-student/<int:id>")
def delete_student(id):

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return """
    <h2>Student Deleted Successfully!</h2>
    <a href="/students">Back to Student List</a>
    """


# -----------------------------
# Users API
# -----------------------------
@app.route("/api/users")
def api_users():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT fullname, email FROM users")
    users = cursor.fetchall()

    conn.close()

    data = []

    for user in users:
        data.append({
            "fullname": user[0],
            "email": user[1]
        })

    return data


# -----------------------------
# Logout
# -----------------------------
@app.route("/logout")
def logout():
    return render_template("index.html", username="Guest")


# -----------------------------
# Run Application
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)