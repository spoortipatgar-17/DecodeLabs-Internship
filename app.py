from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

DATABASE = "database.db"


# ================= DATABASE CONNECTION =================

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ================= CREATE TABLE =================

def create_table():
    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS ideas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        usn TEXT,
        college TEXT,
        title TEXT,
        description TEXT,
        demand TEXT,
        cost TEXT,
        risk TEXT,
        score TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()


create_table()


# ================= HOME PAGE =================

@app.route('/')
def home():
    return render_template('index.html')



# ================= STUDENT LOGIN =================

@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        name = request.form.get('name')
        usn = request.form.get('usn')
        college = request.form.get('college')

        return redirect(
            f"/dashboard?name={name}&usn={usn}&college={college}"
        )

    return render_template('login.html')



# ================= DASHBOARD =================

@app.route('/dashboard')
def dashboard():

    name = request.args.get('name')
    usn = request.args.get('usn')
    college = request.args.get('college')

    conn = get_db()

    ideas = conn.execute(
        "SELECT * FROM ideas"
    ).fetchall()

    conn.close()


    total = len(ideas)

    approved = sum(
        1 for i in ideas if i["status"] == "Approved"
    )

    rejected = sum(
        1 for i in ideas if i["status"] == "Rejected"
    )

    pending = sum(
        1 for i in ideas if i["status"] == "Pending"
    )


    return render_template(
        'dashboard.html',
        name=name,
        usn=usn,
        college=college,
        total=total,
        approved=approved,
        rejected=rejected,
        pending=pending
    )



# ================= SUBMIT IDEA =================

@app.route('/submit', methods=['GET','POST'])
def submit():

    if request.method == 'POST':

        title = request.form.get('title')
        description = request.form.get('description')


        demand = "Medium"
        cost = "Medium"
        risk = "Medium"


        if "AI" in description or "technology" in description:
            demand = "High"


        if "low cost" in description:
            cost = "Low"

        elif "expensive" in description:
            cost = "High"


        if "risk" in description:
            risk = "High"


        score = "Average"


        if demand == "High" and cost != "High":
            score = "Good"

        elif risk == "High":
            score = "Bad"



        conn = get_db()

        conn.execute("""
        INSERT INTO ideas
        (name,usn,college,title,description,demand,cost,risk,score,status)
        VALUES (?,?,?,?,?,?,?,?,?,?)
        """,
        (
            request.form.get('name'),
            request.form.get('usn'),
            request.form.get('college'),
            title,
            description,
            demand,
            cost,
            risk,
            score,
            "Pending"
        ))


        conn.commit()
        conn.close()


        return "Idea Submitted Successfully!"


    return render_template('submit.html')



# ================= VIEW IDEAS =================

@app.route('/view')
def view():

    conn = get_db()

    ideas = conn.execute(
        "SELECT * FROM ideas"
    ).fetchall()

    conn.close()


    return render_template(
        'view.html',
        ideas=ideas
    )



# ================= TEACHER LOGIN =================

@app.route('/teacher', methods=['GET','POST'])
def teacher():

    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')


        if username == "admin" and password == "admin":

            return redirect('/view')

        else:
            return "Invalid Teacher Login"


    return render_template('teacher.html')



# ================= APPROVE =================

@app.route('/approve/<int:id>')
def approve(id):

    conn = get_db()

    conn.execute(
        "UPDATE ideas SET status='Approved' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view')



# ================= REJECT =================

@app.route('/reject/<int:id>')
def reject(id):

    conn = get_db()

    conn.execute(
        "UPDATE ideas SET status='Rejected' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view')



# ================= DELETE =================

@app.route('/delete/<int:id>')
def delete(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM ideas WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view')



# ================= RUN =================

if __name__ == "__main__":
    app.run(debug=True)