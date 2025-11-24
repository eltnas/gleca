from flask import Flask, request, jsonify, send_from_directory
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import email_service
import os

app = Flask(__name__, static_url_path='', static_folder='static')

# Database Configuration
db_config = {
    'host': 'localhost',
    'user': 'gleca',
    'password': 'Gle1245!',
    'database': 'gleca_db'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    if not all([name, email, password]):
        return jsonify({'error': 'Missing fields'}), 400
        
    hashed_password = generate_password_hash(password)
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)', 
                       (name, email, hashed_password))
        conn.commit()
        return jsonify({'message': 'User registered successfully'}), 201
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            return jsonify({'message': 'Login successful', 'user': {'id': user['id'], 'name': user['name']}}), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

@app.route('/api/lessons', methods=['GET'])
def get_lessons():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM lessons')
        lessons = cursor.fetchall()
        return jsonify(lessons)
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

@app.route('/api/lessons/<int:lesson_id>/quiz', methods=['GET'])
def get_quiz(lesson_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT id, question_text, option_a, option_b, option_c, option_d FROM questions WHERE lesson_id = %s', (lesson_id,))
        questions = cursor.fetchall()
        return jsonify(questions)
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

@app.route('/api/submit', methods=['POST'])
def submit_quiz():
    data = request.json
    user_id = data.get('user_id')
    lesson_id = data.get('lesson_id')
    answers = data.get('answers') # Dict of question_id: selected_option
    
    if not all([user_id, lesson_id, answers]):
        return jsonify({'error': 'Missing data'}), 400
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Calculate score
        score = 0
        total_questions = 0
        
        cursor.execute('SELECT id, correct_option FROM questions WHERE lesson_id = %s', (lesson_id,))
        correct_answers = {q['id']: q['correct_option'] for q in cursor.fetchall()}
        
        total_questions = len(correct_answers)
        for q_id, selected in answers.items():
            if int(q_id) in correct_answers and correct_answers[int(q_id)] == selected:
                score += 1
                
        # Save result
        cursor.execute('INSERT INTO results (user_id, lesson_id, score) VALUES (%s, %s, %s)', 
                       (user_id, lesson_id, score))
        conn.commit()
        
        # Get user email
        cursor.execute('SELECT email, name FROM users WHERE id = %s', (user_id,))
        user = cursor.fetchone()
        
        # Send email
        email_service.send_result_email(user['email'], user['name'], score, total_questions)
        
        return jsonify({'score': score, 'total': total_questions}), 200
        
    except mysql.connector.Error as err:
        return jsonify({'error': str(err)}), 500
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
