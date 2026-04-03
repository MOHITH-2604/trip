from flask import Flask, request, jsonify, render_template, session, redirect, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = 'ministry_of_magic_top_secret_key' 

def init_db():
    """Creates the database tables if they don't exist."""
    conn = sqlite3.connect('wizard_users.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, password TEXT)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS admin_credentials 
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    
    c.execute("SELECT * FROM admin_credentials WHERE id=1")
    if not c.fetchone():
        c.execute("INSERT INTO admin_credentials (id, username, password) VALUES (1, 'Minister', 'admin123')")

    conn.commit()
    conn.close()

init_db()


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register_user', methods=['POST'])
def register_user():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    try:
        conn = sqlite3.connect('wizard_users.db')
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()
        return jsonify({"status": "success", "message": "Wizard registered!"})
    except sqlite3.IntegrityError:
        return jsonify({"status": "error", "message": "Wizard ID already exists!"})

@app.route('/login_user', methods=['POST'])
def login_user():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = sqlite3.connect('wizard_users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()
    conn.close()
    
    if user:
        return jsonify({"status": "success", "message": "Welcome back!"})
    else:
        return jsonify({"status": "error", "message": "Invalid credentials!"})

@app.route('/view_database')
def view_database():
    conn = sqlite3.connect('wizard_users.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users")
    all_users = c.fetchall()
    conn.close()
    return jsonify({"DATABASE_CONTENTS": all_users})


@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    """Handles the Admin Login page using Database Credentials."""
    error = None
    if request.method == 'POST':
        entered_user = request.form.get('username')
        entered_pass = request.form.get('password')
        
        conn = sqlite3.connect('wizard_users.db')
        c = conn.cursor()
        c.execute("SELECT username, password FROM admin_credentials WHERE id=1")
        admin_data = c.fetchone()
        conn.close()
        
        if admin_data and entered_user == admin_data[0] and entered_pass == admin_data[1]:
            session['is_admin'] = True  
            return redirect(url_for('admin_page'))
        else:
            error = "Invalid Master Credentials!"
            
    return render_template('admin_login.html', error=error)

@app.route('/admin_logout')
def admin_logout():
    session.pop('is_admin', None) 
    return redirect(url_for('home'))

@app.route('/admin')
def admin_page():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    return render_template('admin.html')

@app.route('/delete_user', methods=['POST'])
def delete_user():
    if not session.get('is_admin'):
        return jsonify({"status": "error", "message": "Unauthorized"}), 403

    data = request.json
    username = data.get('username')
    
    conn = sqlite3.connect('wizard_users.db')
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE username=?", (username,))
    conn.commit()
    conn.close()
    
    return jsonify({"status": "success", "message": f"Wizard {username} has been Obliviated."})

@app.route('/update_admin_credentials', methods=['POST'])
def update_admin_credentials():
    """Allows the admin to change their own username and password."""
    if not session.get('is_admin'):
        return jsonify({"status": "error", "message": "Unauthorized"}), 403

    data = request.json
    new_user = data.get('new_username')
    new_pass = data.get('new_password')

    if not new_user or not new_pass:
        return jsonify({"status": "error", "message": "Fields cannot be empty."})

    conn = sqlite3.connect('wizard_users.db')
    c = conn.cursor()
    c.execute("UPDATE admin_credentials SET username=?, password=? WHERE id=1", (new_user, new_pass))
    conn.commit()
    conn.close()

    return jsonify({"status": "success", "message": "Master credentials updated successfully!"})

@app.route('/generate_itinerary', methods=['POST'])
def generate_itinerary():
    data = request.json
    days = int(data.get('days', 3))
    return jsonify({
        "itinerary": [{"day": i+1, "title": f"Day {i+1}", "activities": [{"time": "Morning", "desc": "Explore!", "cost": 100}], "estCost": 100} for i in range(days)],
        "message": "Success"
    })

if __name__ == '__main__':
    app.run(debug=True)