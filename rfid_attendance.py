import serial
import sqlite3
from datetime import datetime

# اتصال به آردوینو
arduino = serial.Serial('/dev/ttyACM0', 9600)

# اتصال به دیتابیس SQLite
conn = sqlite3.connect('attendance.db')
c = conn.cursor()

# ایجاد جداول در صورت عدم وجود
c.execute('''CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    rfid_uid TEXT UNIQUE
)''')

c.execute('''CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    datetime TEXT,
    status TEXT
)''')

conn.commit()

def find_user_by_uid(uid):
    c.execute("SELECT id, name FROM users WHERE rfid_uid=?", (uid,))
    return c.fetchone()

def register_user(uid):
    name = input("Enter new user's name: ")
    try:
        c.execute("INSERT INTO users (name, rfid_uid) VALUES (?, ?)", (name, uid))
        conn.commit()
        print(f"User {name} added with tag {uid}")
    except sqlite3.IntegrityError:
        print("This tag already assigned!")

def removeUser(uid, name):
    c.execute("DELETE FROM users WHERE rfid_uid=?", (uid,))
    conn.commit()
    print(f"User {name} removed with tag {uid}")


def log_attendance(user_id, status):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO attendance (user_id, datetime, status) VALUES (?, ?, ?)", 
              (user_id, now, status))
    conn.commit()

def toggle_status(user_id):
    c.execute("SELECT status FROM attendance WHERE user_id=? ORDER BY id DESC LIMIT 1", (user_id,))
    last = c.fetchone()
    if last and last[0] == "IN":
        return "OUT"
    return "IN"

def attendance(user): 
    if user is None: 
        print("user not exists.")
        return
    status = toggle_status(user[0])
    log_attendance(user[0], status)
    print(f"{user[1]} {status} at {datetime.now()}")
    
def createUser(user):
    if user:
        print("user already exists.")
        return
    print(f"Unknown card {uid}")
    register_user(uid)
def deleteUser(user):
    if user is None: 
        print("user not exists.")
        return
    removeUser(uid, user[1])


print("System is running...")

while True:
    choice = input("Welcome to manage attendence app \n1-Attendance \n2-Create user \n3-Delete user \n4-Exit\n")
    
    if(choice == "4"): exit()


    print("Scan RFID tag for this user...")
    uid = arduino.readline().decode().strip()
    user = find_user_by_uid(uid)

    match choice:
        case "1":
            attendance(user)
        case "2":
            createUser(user)
        case "3":
            deleteUser(user)
            
