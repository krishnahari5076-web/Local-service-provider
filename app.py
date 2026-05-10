# ===================================================
# Local Services Finder - Flask Application
# ===================================================
# A simple web application where local service
# providers can register and users can book services.
# ===================================================

from flask import Flask, render_template, request, redirect, flash, url_for
import sqlite3

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'localserv_secret_key_2026'

# ===================================================
# Database Helper Function
# ===================================================
def get_db():
    """Connect to SQLite database and return connection"""
    conn = sqlite3.connect('database.db')
    return conn

# ===================================================
# Initialize Database and Insert Sample Data
# ===================================================
def init_db():
    """Create tables and insert sample provider data"""
    conn = get_db()
    cursor = conn.cursor()

    # Create providers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS providers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            phone TEXT NOT NULL,
            service_type TEXT NOT NULL,
            charges TEXT NOT NULL,
            rating TEXT NOT NULL,
            location TEXT NOT NULL
        )
    ''')

    # Create bookings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            provider_name TEXT NOT NULL,
            service_type TEXT NOT NULL,
            booking_status TEXT DEFAULT 'Confirmed'
        )
    ''')

    # Check if sample data already exists
    cursor.execute('SELECT COUNT(*) FROM providers')
    count = cursor.fetchone()[0]

    # Insert sample data only if table is empty
    if count == 0:
        sample_providers = [
            ('Rahul Sharma', 'rahul@email.com', 'pass123', '9876543210', 'Plumber', '500', '4.5', 'Mumbai'),
            ('Priya Patel', 'priya@email.com', 'pass123', '9876543211', 'Electrician', '600', '4.8', 'Delhi'),
            ('Amit Kumar', 'amit@email.com', 'pass123', '9876543212', 'Tutor', '400', '4.7', 'Bangalore'),
            ('Suresh Verma', 'suresh@email.com', 'pass123', '9876543213', 'Carpenter', '550', '4.3', 'Hyderabad'),
            ('Vikram Singh', 'vikram@email.com', 'pass123', '9876543214', 'Mechanic', '700', '4.6', 'Chennai'),
            ('Deepak Joshi', 'deepak@email.com', 'pass123', '9876543215', 'Plumber', '450', '4.2', 'Pune'),
            ('Sneha Reddy', 'sneha@email.com', 'pass123', '9876543216', 'Electrician', '650', '4.9', 'Kolkata'),
            ('Ravi Gupta', 'ravi@email.com', 'pass123', '9876543217', 'Tutor', '350', '4.4', 'Jaipur'),
            ('Manoj Yadav', 'manoj@email.com', 'pass123', '9876543218', 'Carpenter', '500', '4.1', 'Lucknow'),
            ('Arjun Nair', 'arjun@email.com', 'pass123', '9876543219', 'Mechanic', '750', '5.0', 'Kochi'),
        ]

        cursor.executemany('''
            INSERT INTO providers (name, email, password, phone, service_type, charges, rating, location)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_providers)

        print("[OK] Sample provider data inserted successfully!")

    conn.commit()
    conn.close()

# ===================================================
# Route: Home Page
# ===================================================
@app.route('/')
def home():
    """Render the home/landing page"""
    return render_template('index.html')

# ===================================================
# Route: Provider Registration
# ===================================================
@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handle provider registration"""
    if request.method == 'POST':
        # Get form data
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        phone = request.form['phone']
        service_type = request.form['service_type']
        charges = request.form['charges']
        rating = request.form['rating']
        location = request.form['location']

        # Insert into database
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO providers (name, email, password, phone, service_type, charges, rating, location)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (name, email, password, phone, service_type, charges, rating, location))
            conn.commit()
            conn.close()
            flash('Registration successful! Please login.')
            return redirect('/login')
        except sqlite3.IntegrityError:
            flash('Email already registered! Please use a different email.')
            return redirect('/register')

    return render_template('register.html')

# ===================================================
# Route: User Login
# ===================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Check credentials in database
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM providers WHERE email = ? AND password = ?', (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            return redirect('/dashboard')
        else:
            flash('Invalid email or password! Please try again.')
            return redirect('/login')

    return render_template('login.html')

# ===================================================
# Route: Dashboard (View All Providers)
# ===================================================
@app.route('/dashboard')
def dashboard():
    """Display all service providers"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM providers')
    providers = cursor.fetchall()
    conn.close()
    return render_template('dashboard.html', providers=providers)

# ===================================================
# Route: Book a Service
# ===================================================
@app.route('/book/<provider_name>/<service_type>')
def book(provider_name, service_type):
    """Book a service and save to database"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO bookings (provider_name, service_type, booking_status)
        VALUES (?, ?, 'Confirmed')
    ''', (provider_name, service_type))
    conn.commit()
    conn.close()
    return render_template('booking.html', provider_name=provider_name, service_type=service_type)

# ===================================================
# Run the Application
# ===================================================
if __name__ == '__main__':
    # Initialize database when app starts
    init_db()
    print("[*] LocalServ is running at http://127.0.0.1:5000")
    app.run(debug=True)
