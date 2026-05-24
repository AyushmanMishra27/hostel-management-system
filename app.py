from flask import Flask, render_template, request, redirect
import mysql.connector

def success_msg(text):
    return f"""
    <div style='
        display:flex;
        justify-content:center;
        align-items:center;
        height:100vh;
        font-family:Segoe UI;
    '>
        <h2 style='
            background:rgba(255,255,255,0.9);
            padding:20px 40px;
            border-radius:10px;
            color:green;
            box-shadow:0 0 10px rgba(0,0,0,0.2);
        '>
            ✅ {text}
        </h2>
    </div>
    """
app = Flask(__name__)

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="hostel_db"
)

cursor = db.cursor(buffered=True)

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # login check logic
        if username == "admin" and password == "1234":
            return redirect('/dashboard')
        else:
            return "Invalid Login"

    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')
@app.route('/add_student')
def add_student_page():
    return render_template('add_student.html')


@app.route('/add_student', methods=['POST'])
def add_student():
    name = request.form['name']
    room = int(request.form['room'])
    course = request.form['course']

    # check if room already assigned
    cursor.execute("SELECT COUNT(*) FROM students WHERE room=%s", (room,))
    count = cursor.fetchone()[0]

    if count > 0:
        # find next available room
        next_room = room + 1

        while next_room <= 50:
            cursor.execute("SELECT COUNT(*) FROM students WHERE room=%s", (next_room,))
            if cursor.fetchone()[0] == 0:
                break
            next_room += 1

        if next_room > 50:
            return "<h2 style='color:red;'>All rooms are full!</h2>"

        return f"<h2 style='color:red;'>Room already assigned! Try Room {next_room}</h2>"

    # insert if free
    query = "INSERT INTO students (name, room, course) VALUES (%s, %s, %s)"
    cursor.execute(query, (name, room, course))
    db.commit()

    return """
<div style='
    display:flex;
    justify-content:center;
    align-items:center;
    height:100vh;
    font-family:Segoe UI;
'>
    <h2 style='
        background:rgba(255,255,255,0.9);
        padding:20px 40px;
        border-radius:10px;
        color:green;
        box-shadow:0 0 10px rgba(0,0,0,0.2);
    '>
        ✅ Student Added Successfully
    </h2>
</div>
"""

@app.route('/students')
def show_students():
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    return render_template('students.html', students=data)

@app.route('/delete_student/<int:id>')
def delete_student(id):
    query = "DELETE FROM students WHERE id=%s"
    cursor.execute(query, (id,))
    db.commit()
    return redirect('/students')

@app.route('/rooms')
def rooms():
    total_rooms = list(range(1, 51))  # 20 rooms (change kar sakta hai)
    
    cursor.execute("SELECT room FROM students")
    data = cursor.fetchall()

    occupied_rooms = [int(r[0]) for r in data]

    return render_template('rooms.html', rooms=total_rooms, occupied_rooms=occupied_rooms)

@app.route('/update_student/<int:id>', methods=['POST'])
def update_student(id):
    name = request.form['name']
    room = request.form['room']
    course = request.form['course']

    query = "UPDATE students SET name=%s, room=%s, course=%s WHERE id=%s"
    cursor.execute(query, (name, room, course, id))
    db.commit()

    return redirect('/students')

@app.route('/edit_student/<int:id>')
def edit_student(id):
    cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
    data = cursor.fetchone()
    return render_template('edit_student.html', student=data)

@app.route('/add_notice', methods=['GET', 'POST'])
def add_notice():
    if request.method == 'POST':
        title = request.form['title']
        message = request.form['message']

        query = "INSERT INTO notice (title, message) VALUES (%s, %s)"
        cursor.execute(query, (title, message))
        db.commit()

        return success_msg("Notice Added Successfully")

    return render_template('add_notice.html')

@app.route('/notices')
def show_notices():
    cursor.execute("SELECT * FROM notice ORDER BY id DESC")
    data = cursor.fetchall()
    return render_template('notices.html', notices=data)

@app.route('/create_poll', methods=['GET', 'POST'])
def create_poll():
    if request.method == 'POST':
        option1 = request.form['option1']
        option2 = request.form['option2']
        option3 = request.form['option3']
        option4 = request.form['option4']

        query = """INSERT INTO poll 
                   (option1, option2, option3, option4) 
                   VALUES (%s, %s, %s, %s)"""
        cursor.execute(query, (option1, option2, option3, option4))
        db.commit()

        return success_msg("Poll Created Successfully")
    return render_template('create_poll.html')

@app.route('/vote')
def show_vote():
    cursor.execute("SELECT * FROM poll ORDER BY id DESC LIMIT 1")
    poll = cursor.fetchone()
    return render_template('vote.html', poll=poll)


@app.route('/vote', methods=['POST'])
def submit_vote():
    choice = request.form['choice']

    if choice == "1":
        cursor.execute("UPDATE poll SET votes1 = votes1 + 1 ORDER BY id DESC LIMIT 1")
    elif choice == "2":
        cursor.execute("UPDATE poll SET votes2 = votes2 + 1 ORDER BY id DESC LIMIT 1")
    elif choice == "3":
        cursor.execute("UPDATE poll SET votes3 = votes3 + 1 ORDER BY id DESC LIMIT 1")
    elif choice == "4":
        cursor.execute("UPDATE poll SET votes4 = votes4 + 1 ORDER BY id DESC LIMIT 1")

    db.commit()

    return success_msg("Vote Submitted Successfully")

@app.route('/result')
def result():
    cursor.execute("SELECT * FROM poll ORDER BY id DESC LIMIT 1")
    poll = cursor.fetchone()

    votes = [poll[5], poll[6], poll[7], poll[8]]
    options = [poll[1], poll[2], poll[3], poll[4]]

    max_votes = max(votes)

    # find all winners (tie handling)
    winners = []
    for i in range(4):
        if votes[i] == max_votes:
            winners.append(options[i])

    return render_template('result.html', poll=poll, winners=winners, max_votes=max_votes)

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/admin_login', methods=['POST'])
def admin_login():
    username = request.form['username']
    password = request.form['password']

    if username == "admin" and password == "1234":
        return redirect('/dashboard')
    else:
        return "Invalid Admin Login"


@app.route('/student_dashboard')
def student_dashboard():
    return render_template('student_dashboard.html')

@app.route('/delete_notice/<int:id>')
def delete_notice(id):
    cursor.execute("DELETE FROM notice WHERE id=%s", (id,))
    db.commit()
    return redirect('/notices')

if __name__ == '__main__':
    app.run(debug=True)