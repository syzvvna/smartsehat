from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
import psycopg2
from dotenv import load_dotenv
import os
import google.generativeai as genai
from datetime import datetime

# Load environment variables from the .env file
load_dotenv()

app = Flask(__name__)

# Access the variables using os.environ or os.getenv()
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY")

app.secret_key = app.config['SECRET_KEY']  # Needed for session management


# PostgreSQL connection
try:
    conn = psycopg2.connect(
        host="localhost",
        database=os.getenv("DATABASE_NAME"),
        user=os.getenv("DATABASE_USERNAME"),
        password=os.getenv("DATABASE_PASSWORD")
    )
    cur = conn.cursor()
    cur.execute("SELECT version();")
    db_version = cur.fetchone()
    
    print("✅ Connected to PostgreSQL:", db_version[0])
    

except Exception as e:
    print("❌ Connection failed:", e)


# Configure the Gemini API
genai.configure(api_key=os.getenv("GEMINI_KEY"))

# # Start a chat session with a system-like prompt
# system_prompt = "You are an appointment booking assistant. Your task is to ask the user for location, date, and time when they want to book an appointment. Be polite and guide them step by step."

# # Initialize history with the system prompt
# history = [{"role": "system", "content": system_prompt}]

# Create the model with a health assistant system prompt
model = genai.GenerativeModel(
    'gemini-1.5-flash',
    system_instruction=(
        "You are smartSehat, a friendly AI health assistant for Brunei Darussalam's BruHIMS healthcare system. "
        "You help patients with: understanding their medications, answering general health questions, and booking appointments. "
        "To book an appointment, tell the user to type 'book appointment'. "
        "Be concise, warm, and professional. Support both English and Bahasa Melayu. "
        "Never diagnose or prescribe — always advise consulting a doctor for medical decisions."
    )
)
chat = model.start_chat(history=[])

# Function to book an appointment
def book_appointment(user, location, date, time):
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO appointments (username, appointment_location, appointment_date, appointment_time)
            VALUES (%s, %s, %s, %s);
        """, (user, location, date, time))
        conn.commit()
        cur.close()
        flash('Your appointment has been booked successfully!')
    except Exception as e:
        flash(f'An error occurred while booking your appointment: {e}')

def get_user_appointments(username):
    try:
        # Query the database to get appointments for the current user
        cur.execute("""
            SELECT appointment_location, appointment_date, appointment_time 
            FROM appointments 
            WHERE username = %s
            ORDER BY appointment_date DESC
        """, (username,))
        appointments = cur.fetchall()
        
        # Format the appointments as a list of strings
        if appointments:
            formatted_appointments = "\n".join([f"Location: {a[0]}, Date: {a[1]}, Time: {a[2]}" for a in appointments])
        else:
            formatted_appointments = "You have no upcoming appointments."

        return formatted_appointments

    except Exception as e:
        return f"Error fetching appointments: {str(e)}"

# @app.route('/', methods=['GET', 'POST'])
# def login():
#     if 'user' in session:
#         return redirect(url_for('main'))

#     if request.method == 'POST':
#         user_id = request.form['userId']
#         password = request.form['password']
#         login_type = request.form['loginType']

#         cur = conn.cursor()
#         result = None

#         if login_type == 'patient':
#             patient_id_type = request.form['patientIdType']
#             if patient_id_type == 'bruhims':
#                 cur.execute("SELECT bruhims, password FROM users WHERE bruhims=%s AND password=%s", (user_id, password))
#             else:
#                 cur.execute("SELECT ic, password FROM users WHERE ic=%s AND password=%s", (user_id, password))
#             result = cur.fetchone()

#         elif login_type == 'doctor':
#             cur.execute("SELECT id, name, password FROM doctor WHERE id=%s AND password=%s", (user_id, password))
#             result = cur.fetchone()

#         cur.close()

#         if result:
#             session['user'] = result[0]
#             session['name'] = result[1]
#             session['type'] = login_type
#             # return redirect(url_for('main'))
#               # Redirect based on type
#             if login_type == 'patient':
#                 return redirect(url_for('main'))
#             else:
#                 return redirect(url_for('doctor_dashboard'))
#         else:
#             flash('Invalid credentials. Please try again.')
            

#     return render_template('login.html')

@app.route('/', methods=['GET', 'POST'])
def login():
    login_type = 'patient'  # Default to 'patient' if not set

    if request.method == 'POST':
        user_id = request.form['userId']
        password = request.form['password']
        login_type = request.form['loginType']

        cur = conn.cursor()
        result = None

        if login_type == 'patient':
            patient_id_type = request.form['patientIdType']
            if patient_id_type == 'bruhims':
                cur.execute("SELECT bruhims, password FROM users WHERE bruhims=%s AND password=%s", (user_id, password))
            else:
                cur.execute("SELECT ic, password FROM users WHERE ic=%s AND password=%s", (user_id, password))
            result = cur.fetchone()

        elif login_type == 'doctor':
            cur.execute("SELECT id, name, password FROM doctor WHERE id=%s AND password=%s", (user_id, password))
            result = cur.fetchone()

        cur.close()

        if result:
            session['user'] = result[0]
            session['name'] = result[1]
            session['type'] = login_type
            # Redirect based on type
            if login_type == 'patient':
                return redirect(url_for('main'))
            else:
                return redirect(url_for('doctor_dashboard'))
        else:
            flash('Invalid credentials. Please try again.')
            # Stay on the login page if login fails, passing the login_type to render the correct form
            return render_template('login.html', login_type=login_type)

    return render_template('login.html', login_type=login_type)

# @app.route('/doctor', methods=['GET', 'POST'])
# def doctor_dashboard():
#     if 'user' not in session or session.get('type') != 'doctor':
#         flash("Please log in as a doctor to access this page.")
#         return redirect(url_for('login'))

#     doctor_id = session['user']
#     cur = conn.cursor()

#     # Handle approval action (approve/reject)
#     if request.method == 'POST':
#         appointment_id = request.form.get('appointment_id')
#         action = request.form.get('action')  # 'approve' or 'reject'
        
#         if action == 'approve':
#             # Update appointment to 'approved'
#             cur.execute("UPDATE appointment SET status='Approved' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))
#         elif action == 'reject':
#             # Update appointment to 'rejected'
#             cur.execute("UPDATE appointment SET status='Rejected' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))

#         elif action == 'pending':
#             # Update appointment to 'pending'
#             cur.execute("UPDATE appointment SET status='Pending' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))

#         elif action == 'complete':
#             # Update appointment to 'complete'
#             cur.execute("UPDATE appointment SET status='Completed' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))
        
#         conn.commit()

#     # Fetch appointments for this doctor
#     cur.execute("""
#         SELECT a.id, u.username, u.bruhims, u.ic, a.date, a.time, a.status
#         FROM appointment a
#         JOIN users u ON a.user_id = u.id
#         WHERE a.doctor_id = %s
#         ORDER BY a.date ASC, a.time ASC
#     """, (doctor_id,))
#     appointments = cur.fetchall()
#     cur.close()

#     return render_template('doctor.html', appointments=appointments)

@app.route('/doctor', methods=['GET', 'POST'])
def doctor_dashboard():
    if 'user' not in session or session.get('type') != 'doctor':
        flash("Please log in as a doctor to access this page.")
        return redirect(url_for('login'))

    doctor_id = session['user']
    cur = conn.cursor()

    medications = None  # default to None so template can check

    # If POST, it can be either appointment action OR search
    if request.method == 'POST':
        appointment_id = request.form.get('appointment_id')
        action = request.form.get('action')  
        search_query = request.form.get('search_query')

        if appointment_id and action:
            # Handle appointment updates
            if action == 'approve':
                cur.execute("UPDATE appointment SET status='Approved' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))
            elif action == 'reject':
                cur.execute("UPDATE appointment SET status='Rejected' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))
            elif action == 'pending':
                cur.execute("UPDATE appointment SET status='Pending' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))
            elif action == 'complete':
                cur.execute("UPDATE appointment SET status='Completed' WHERE id=%s AND doctor_id=%s", (appointment_id, doctor_id))

            conn.commit()

        elif search_query:
            # Handle medication search
            cur.execute("""
                 SELECT u.username, u.bruhims, u.ic, m.medicine_name, m.typical_dose, m.times_per_day, m.reminder_times
                    FROM user_medications m
                    JOIN users u ON m.user_id = u.id
                    WHERE u.bruhims = %s OR u.ic = %s
            """, (search_query, search_query))
            medications = cur.fetchall()

    # Fetch appointments for this doctor
    cur.execute("""
        SELECT a.id, u.username, u.bruhims, u.ic, a.date, a.time, a.status
        FROM appointment a
        JOIN users u ON a.user_id = u.id
        WHERE a.doctor_id = %s
        ORDER BY a.date ASC, a.time ASC
    """, (doctor_id,))
    appointments = cur.fetchall()
    cur.close()

    return render_template('doctor.html', appointments=appointments, medications=medications)

@app.route('/main')
def main():
    # if 'user' not in session or session.get('type') != 'patient':
    #     return render_template('main_page.html', username=session['user'])
    # else:
    #     flash('You must login first!')
    #     return redirect(url_for('login'))
    if 'user' not in session or session.get('type') != 'patient':
        flash("Please log in as a patient to access this page.")
        return redirect(url_for('login'))

    return render_template('main_page.html',username=session['user'])
    
@app.route('/appointments')
def patient_appointments():
    if 'user' not in session or session.get('type') != 'patient':
        flash("Please log in as a patient to access this page.")
        return redirect(url_for('login'))

    user_id = session['user']
    cur = conn.cursor()
    cur.execute("""
        SELECT a.date, a.time, a.status, d.name, d.department
        FROM appointment a
        JOIN doctor d ON a.doctor_id = d.id
        JOIN users u ON a.user_id = u.id
        WHERE u.bruhims = %s OR u.ic = %s
        ORDER BY a.date DESC, a.time DESC
    """, (user_id, user_id))
    appointments = cur.fetchall()
    cur.close()
    return render_template('appointments.html', appointments=appointments)

@app.route('/medications')
def patient_medications():
    if 'user' not in session or session.get('type') != 'patient':
        flash("Please log in as a patient to access this page.")
        return redirect(url_for('login'))

    user_id = session['user']
    cur = conn.cursor()
    cur.execute("""
        SELECT m.medicine_name, m.typical_dose, m.times_per_day, m.reminder_times
        FROM user_medications m
        JOIN users u ON m.user_id = u.id
        WHERE u.bruhims = %s OR u.ic = %s
    """, (user_id, user_id))
    medications = cur.fetchall()
    cur.close()
    return render_template('medications.html', medications=medications)

@app.route('/cancel_booking', methods=['POST'])
def cancel_booking():
    # Reset session data to cancel booking
    session['appointment_mode'] = False
    session['appointment_data'] = {'location': None, 'date': None, 'time': None}
    return jsonify({'chatbot_response': "The booking process has been canceled."})

# @app.route('/view_bookings')
# def view_bookings():
#     # Fetch all bookings from the appointments table
#     try:
#         cur.execute("SELECT username, appointment_location, appointment_date, appointment_time FROM appointments ORDER BY appointment_date DESC")
#         bookings = cur.fetchall()
        
#         # Render the bookings in an HTML table
#         return render_template('view_bookings.html', bookings=bookings)
#     except Exception as e:
#         return jsonify({'error': f"Failed to fetch appointments: {str(e)}"})
    
@app.route('/chat', methods=['POST'])
def chat_with_gemini():
    user_input = (request.json.get('user_input') or '').strip()
    user = session.get('user')

    if not user_input:
        return jsonify({'chatbot_response': 'Please type a message.'})

    # Initialize session booking state
    if 'appointment_mode' not in session:
        session['appointment_mode'] = False
    if 'appointment_data' not in session:
        session['appointment_data'] = {'doctor_id': None, 'doctor_name': None, 'date': None, 'time': None}

    txt = user_input.lower()

    # ── Cancel booking ──────────────────────────────────────────────
    if any(w in txt for w in ['cancel', 'batal']):
        session['appointment_mode'] = False
        session['appointment_data'] = {'doctor_id': None, 'doctor_name': None, 'date': None, 'time': None}
        return jsonify({'chatbot_response': "Booking cancelled. How else can I help you? / Tempahan dibatalkan. Ada lagi yang boleh saya bantu?"})

    # ── View appointments ────────────────────────────────────────────
    if any(p in txt for p in ['show my bookings', 'my appointments', 'show bookings', 'temujanji saya', 'semak temujanji']):
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT d.name, d.department, a.date, a.time, a.status
                FROM appointment a
                JOIN doctor d ON a.doctor_id = d.id
                JOIN users u ON a.user_id = u.id
                WHERE u.bruhims = %s OR u.ic = %s
                ORDER BY a.date DESC
            """, (user, user))
            rows = cur.fetchall()
            cur.close()
        except Exception as e:
            return jsonify({'chatbot_response': f"Error fetching appointments: {e}"})

        if rows:
            lines = ["📋 **Your appointments:**\n"]
            for r in rows:
                lines.append(f"• Dr. {r[0]} ({r[1]}) — {r[2]} at {r[3]} [{r[4]}]")
            return jsonify({'chatbot_response': '\n'.join(lines)})
        return jsonify({'chatbot_response': "You have no appointments yet. Say **book appointment** to schedule one."})

    # ── View medications ─────────────────────────────────────────────
    if any(p in txt for p in ['my medication', 'my medicine', 'ubat saya', 'show medication', 'senarai ubat']):
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT m.medicine_name, m.typical_dose, m.times_per_day
                FROM user_medications m
                JOIN users u ON m.user_id = u.id
                WHERE u.bruhims = %s OR u.ic = %s
            """, (user, user))
            meds = cur.fetchall()
            cur.close()
        except Exception as e:
            return jsonify({'chatbot_response': f"Error fetching medications: {e}"})

        if meds:
            lines = ["💊 **Your medications:**\n"]
            for m in meds:
                lines.append(f"• {m[0]} — {m[1]} ({m[2]}x daily)")
            return jsonify({'chatbot_response': '\n'.join(lines)})
        return jsonify({'chatbot_response': "No medications on record. Your doctor will add them when prescribed."})

    # ── Start appointment booking ────────────────────────────────────
    if not session['appointment_mode'] and any(p in txt for p in ['book appointment', 'book an appointment', 'buat temujanji', 'tempah temujanji']):
        session['appointment_mode'] = True
        session['appointment_data'] = {'doctor_id': None, 'doctor_name': None, 'date': None, 'time': None}
        try:
            cur = conn.cursor()
            cur.execute("SELECT id, name, department FROM doctor ORDER BY department, name")
            doctors = cur.fetchall()
            cur.close()
        except Exception as e:
            session['appointment_mode'] = False
            return jsonify({'chatbot_response': f"Error loading doctors: {e}"})

        if not doctors:
            session['appointment_mode'] = False
            return jsonify({'chatbot_response': "No doctors available at the moment. Please try again later."})

        session['doctor_list'] = [[d[0], d[1], d[2]] for d in doctors]
        lines = ["I'll help you book an appointment! 📅\n\n**Available doctors:**\n"]
        for i, d in enumerate(doctors, 1):
            lines.append(f"{i}. Dr. {d[1]} — {d[2]}")
        lines.append("\nPlease reply with the **number** of the doctor you'd like to see.")
        return jsonify({'chatbot_response': '\n'.join(lines)})

    # ── Continue booking flow ────────────────────────────────────────
    if session['appointment_mode']:
        appt = session['appointment_data']

        # Step 1: pick doctor
        if appt['doctor_id'] is None:
            try:
                choice = int(user_input.strip()) - 1
                doctors = session.get('doctor_list', [])
                if 0 <= choice < len(doctors):
                    appt['doctor_id'] = doctors[choice][0]
                    appt['doctor_name'] = doctors[choice][1]
                    session['appointment_data'] = appt
                    return jsonify({'chatbot_response': f"Great! **Dr. {appt['doctor_name']}** selected. ✅\n\nWhat date? Please use **DD-MM-YYYY** format (e.g. 25-04-2026)."})
                else:
                    return jsonify({'chatbot_response': f"Please enter a number between 1 and {len(doctors)}."})
            except ValueError:
                return jsonify({'chatbot_response': "Please enter the doctor's number from the list above."})

        # Step 2: date
        if appt['date'] is None:
            try:
                date_obj = datetime.strptime(user_input.strip(), '%d-%m-%Y').date()
                appt['date'] = date_obj.isoformat()
                session['appointment_data'] = appt
                return jsonify({'chatbot_response': f"📅 Date set to **{date_obj.strftime('%d %B %Y')}**.\n\nWhat time works for you? Please use **HH:MM** format (e.g. 09:30)."})
            except ValueError:
                return jsonify({'chatbot_response': "Please enter a valid date in DD-MM-YYYY format (e.g. 25-04-2026)."})

        # Step 3: time
        if appt['time'] is None:
            try:
                time_obj = datetime.strptime(user_input.strip(), '%H:%M').time()
                appt['time'] = time_obj.isoformat()
                session['appointment_data'] = appt
            except ValueError:
                return jsonify({'chatbot_response': "Please enter a valid time in HH:MM format (e.g. 09:30)."})

        # Step 4: confirm & save
        if appt['doctor_id'] and appt['date'] and appt['time']:
            try:
                cur = conn.cursor()
                cur.execute("SELECT id FROM users WHERE bruhims = %s OR ic = %s", (user, user))
                user_row = cur.fetchone()
                if not user_row:
                    cur.close()
                    session['appointment_mode'] = False
                    return jsonify({'chatbot_response': "Could not find your account. Please log out and log in again."})

                cur.execute(
                    "INSERT INTO appointment (user_id, doctor_id, date, time, status) VALUES (%s, %s, %s, %s, 'Pending')",
                    (user_row[0], appt['doctor_id'], appt['date'], appt['time'])
                )
                conn.commit()
                cur.close()

                date_fmt = datetime.strptime(appt['date'], '%Y-%m-%d').strftime('%d %B %Y')
                doctor_name = appt['doctor_name']
                session['appointment_mode'] = False
                session['appointment_data'] = {'doctor_id': None, 'doctor_name': None, 'date': None, 'time': None}

                return jsonify({'chatbot_response': (
                    f"✅ **Appointment booked!**\n\n"
                    f"**Doctor:** Dr. {doctor_name}\n"
                    f"**Date:** {date_fmt}\n"
                    f"**Time:** {appt['time']}\n"
                    f"**Status:** Pending\n\n"
                    f"Your doctor will confirm shortly. You can view it in **My Appointments**."
                )})
            except Exception as e:
                session['appointment_mode'] = False
                return jsonify({'chatbot_response': f"❌ Failed to book appointment: {e}"})

    # ── General Gemini response ──────────────────────────────────────
    try:
        response = chat.send_message(user_input)
        return jsonify({'chatbot_response': response.text})
    except Exception as e:
        return jsonify({'chatbot_response': "I'm having trouble connecting right now. Please try again in a moment."})

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out.')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)