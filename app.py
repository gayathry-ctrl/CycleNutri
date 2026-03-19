from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import datetime
import os
from statistics import mean

from modules.irregularity_classifier import classify_irregularity
from modules.cycle_phase_detector import detect_cycle_phase, predict_next_period
from modules.nutrition_engine import generate_meal_plan

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'cyclenutri_dev_secret')


def get_db():
    conn = sqlite3.connect('database/cyclenutri.db')
    conn.row_factory = sqlite3.Row
    return conn



def build_prediction_summary(prediction, cycle, lifestyle_score, symptom_score):
    result = prediction.get('result', 'Unknown')
    stability_score = prediction.get('regularity_score')

    if result == 'Unknown':
        trust_note = 'Prediction is unavailable right now. Complete setup and model loading to see cycle analysis.'
    elif stability_score is not None and stability_score >= 75:
        trust_note = 'This result suggests a fairly steady cycle pattern based on your latest entries.'
    elif stability_score is not None and stability_score >= 45:
        trust_note = 'This result suggests moderate variation, so tracking the next few cycles will be useful.'
    else:
        trust_note = 'This result suggests stronger irregularity signals, so regular tracking is especially important.'

    highlights = []
    if cycle['cycle_variation'] is not None:
        highlights.append(f"Cycle variation: {cycle['cycle_variation']} days")
    highlights.append(f"Symptom score: {symptom_score}/18")
    highlights.append(f"Lifestyle score: {lifestyle_score}/100")

    return {
        'status_text': prediction.get('status_text', result),
        'stability_score': stability_score,
        'trust_note': trust_note,
        'highlights': highlights
    }


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register')
def register():
    return render_template('register.html')


@app.route('/login')
def login():
    return render_template('login.html')


@app.route('/cycle')
def cycle():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('cycle.html')


@app.route('/symptoms')
def symptoms():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('symptoms.html')


@app.route('/lifestyle')
def lifestyle():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('lifestyle.html')


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')


@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('history.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json or {}

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    age = data.get('age')
    bmi = data.get('bmi')
    height = data.get('height')
    weight = data.get('weight')

    if not all([name, email, password, age, bmi]):
        return jsonify({'error': 'Missing required fields'}), 400

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': 'Email already registered'}), 400

    password_hash = generate_password_hash(password)
    cursor.execute(
        '''
        INSERT INTO users (name, email, password_hash, age, bmi, height, weight)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''',
        (name, email, password_hash, age, bmi, height, weight)
    )

    conn.commit()
    conn.close()
    return jsonify({'message': 'Registration successful'}), 200


@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json or {}

    email = data.get('email')
    password = data.get('password')

    if not all([email, password]):
        return jsonify({'error': 'Missing email or password'}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, password_hash FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()

    if not user or not check_password_hash(user['password_hash'], password):
        return jsonify({'error': 'Invalid credentials'}), 401

    session['user_id'] = user['id']
    session['user_name'] = user['name']
    return jsonify({'message': 'Login successful', 'user_name': user['name']}), 200


@app.route('/api/cycle', methods=['POST'])
def api_cycle():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json or {}
    user_id = session['user_id']

    last_period_date = data.get('last_period_date')
    cycle_length = data.get('cycle_length')
    period_duration = data.get('period_duration')
    user_reported_regularity = data.get('user_reported_regularity')
    cycle_variation = data.get('cycle_variation')

    if not all([last_period_date, cycle_length, period_duration, user_reported_regularity]):
        return jsonify({'error': 'Missing required fields'}), 400

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        '''
        INSERT INTO cycles (user_id, last_period_date, cycle_length, period_duration,
                            cycle_variation, user_reported_regularity)
        VALUES (?, ?, ?, ?, ?, ?)
        ''',
        (user_id, last_period_date, cycle_length, period_duration, cycle_variation, user_reported_regularity)
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'Cycle data saved'}), 200


@app.route('/api/symptoms', methods=['POST'])
def api_symptoms():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json or {}
    user_id = session['user_id']

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        '''
        INSERT INTO symptoms (
            user_id, cramps, bloating, fatigue, headache, acne,
            breast_tenderness, back_pain, nausea, dizziness, joint_pain,
            mood_swings, anxiety, irritability, depression,
            insomnia, excessive_sleepiness, cravings, symptom_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            user_id,
            data.get('cramps', 0),
            data.get('bloating', 0),
            data.get('fatigue', 0),
            data.get('headache', 0),
            data.get('acne', 0),
            data.get('breast_tenderness', 0),
            data.get('back_pain', 0),
            data.get('nausea', 0),
            data.get('dizziness', 0),
            data.get('joint_pain', 0),
            data.get('mood_swings', 0),
            data.get('anxiety', 0),
            data.get('irritability', 0),
            data.get('depression', 0),
            data.get('insomnia', 0),
            data.get('excessive_sleepiness', 0),
            data.get('cravings', ''),
            data.get('symptom_score', 0)
        )
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'Symptoms saved'}), 200


@app.route('/api/lifestyle', methods=['POST'])
def api_lifestyle():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json or {}
    user_id = session['user_id']

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        '''
        INSERT INTO lifestyle (
            user_id, sleep_hours, exercise, stress, water_intake,
            diet_type, caffeine, alcohol, lifestyle_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            user_id,
            data.get('sleep_hours'),
            data.get('exercise'),
            data.get('stress'),
            data.get('water_intake'),
            data.get('diet_type'),
            data.get('caffeine', 0),
            data.get('alcohol', 0),
            data.get('lifestyle_score')
        )
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'Lifestyle saved'}), 200


@app.route('/api/dashboard', methods=['GET'])
def api_dashboard():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']
    user_name = session.get('user_name', 'User')

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT age, bmi FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    cursor.execute(
        '''
        SELECT id, last_period_date, cycle_length, cycle_variation, period_duration
        FROM cycles
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 1
        ''',
        (user_id,)
    )
    cycle = cursor.fetchone()
    cursor.execute('SELECT * FROM symptoms WHERE user_id = ? ORDER BY created_at DESC LIMIT 1', (user_id,))
    symptoms_row = cursor.fetchone()
    cursor.execute('SELECT * FROM lifestyle WHERE user_id = ? ORDER BY created_at DESC LIMIT 1', (user_id,))
    lifestyle = cursor.fetchone()
    conn.close()

    if not all([user, cycle, symptoms_row, lifestyle]):
        return jsonify({
            'user_name': user_name,
            'message': 'Please complete all forms (cycle, symptoms, lifestyle) to get recommendations'
        }), 200

    phase_data = detect_cycle_phase(cycle['last_period_date'], cycle['cycle_length'])

    try:
        from modules.irregularity_model import predict_irregularity
        prediction = predict_irregularity(
            cycle['cycle_length'],
            cycle['cycle_variation'] or 5,
            symptoms_row['symptom_score'],
            lifestyle['lifestyle_score'],
            user['age'],
            user['bmi']
        )
    except Exception:
        prediction = {
            'result': 'Unknown',
            'explanation': 'ML model not trained yet. Run train_model.py first.'
        }

    if prediction['result'] != 'Unknown':
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM predictions WHERE user_id = ? AND cycle_id = ?', (user_id, cycle['id']))
        cursor.execute(
            '''
            INSERT INTO predictions (
                user_id, cycle_id, prediction_result, cycle_phase, confidence, irregularity_score
            ) VALUES (?, ?, ?, ?, ?, ?)
            ''',
            (
                user_id,
                cycle['id'],
                prediction['result'],
                phase_data['phase'],
                None,
                prediction.get('regularity_score')
            )
        )
        conn.commit()
        conn.close()

    symptoms_dict = {
        'cramps': symptoms_row['cramps'],
        'bloating': symptoms_row['bloating'],
        'fatigue': symptoms_row['fatigue'],
        'headache': symptoms_row['headache'],
        'acne': symptoms_row['acne'],
        'breast_tenderness': symptoms_row['breast_tenderness'],
        'back_pain': symptoms_row['back_pain'],
        'nausea': symptoms_row['nausea'],
        'dizziness': symptoms_row['dizziness'],
        'joint_pain': symptoms_row['joint_pain'],
        'mood_swings': symptoms_row['mood_swings'],
        'anxiety': symptoms_row['anxiety'],
        'irritability': symptoms_row['irritability'],
        'depression': symptoms_row['depression'],
        'insomnia': symptoms_row['insomnia'],
        'excessive_sleepiness': symptoms_row['excessive_sleepiness']
    }

    meal_plan = generate_meal_plan(
        lifestyle['diet_type'],
        phase_data['phase'],
        prediction['result'],
        symptoms_dict,
        symptoms_row['cravings']
    )

    prediction_summary = build_prediction_summary(
        prediction,
        cycle,
        lifestyle['lifestyle_score'],
        symptoms_row['symptom_score']
    )

    return jsonify({
        'user_name': user_name,
        'cycle_phase': phase_data,
        'prediction': prediction,
        'prediction_summary': prediction_summary,
        'nutrition': {
            'breakfast': meal_plan['breakfast'],
            'lunch': meal_plan['lunch'],
            'dinner': meal_plan['dinner'],
            'snacks': meal_plan['snacks']
        },
        'cravings': symptoms_row['cravings'],
        'alternatives': meal_plan['alternatives']
    }), 200


@app.route('/api/get_periods', methods=['GET'])
def api_get_periods():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        '''
        SELECT id, start_date, end_date, duration, notes
        FROM period_logs
        WHERE user_id = ?
        ORDER BY start_date DESC
        ''',
        (user_id,)
    )
    periods = [
        {
            'id': row['id'],
            'start_date': row['start_date'],
            'end_date': row['end_date'],
            'duration': row['duration'],
            'notes': row['notes']
        }
        for row in cursor.fetchall()
    ]

    cursor.execute(
        '''
        SELECT last_period_date, cycle_length, period_duration
        FROM cycles
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 1
        ''',
        (user_id,)
    )
    cycle = cursor.fetchone()
    conn.close()

    predicted_period = None
    latest_cycle = None
    if cycle:
        latest_cycle = {
            'last_period_date': cycle['last_period_date'],
            'cycle_length': cycle['cycle_length'],
            'period_duration': cycle['period_duration']
        }
        predicted_period = {
            'predicted_date': predict_next_period(cycle['last_period_date'], cycle['cycle_length']),
            'expected_duration': cycle['period_duration']
        }

    return jsonify({'periods': periods, 'predicted_period': predicted_period, 'latest_cycle': latest_cycle}), 200


@app.route('/api/log_period', methods=['POST'])
def api_log_period():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    data = request.json or {}
    user_id = session['user_id']
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    notes = data.get('notes', '')

    if not start_date:
        return jsonify({'error': 'Start date is required'}), 400

    duration = None
    if end_date:
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        duration = (end - start).days + 1

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        '''
        SELECT id FROM period_logs
        WHERE user_id = ? AND start_date = ?
        ORDER BY created_at DESC
        LIMIT 1
        ''',
        (user_id, start_date)
    )
    existing_period = cursor.fetchone()

    if existing_period:
        cursor.execute(
            '''
            UPDATE period_logs
            SET end_date = ?, duration = ?, notes = ?
            WHERE id = ?
            ''',
            (end_date, duration, notes, existing_period['id'])
        )
    else:
        cursor.execute(
            '''
            INSERT INTO period_logs (user_id, start_date, end_date, duration, notes)
            VALUES (?, ?, ?, ?, ?)
            ''',
            (user_id, start_date, end_date, duration, notes)
        )

    cursor.execute(
        '''
        UPDATE cycles
        SET last_period_date = ?
        WHERE user_id = ?
          AND id = (
              SELECT id FROM cycles
              WHERE user_id = ?
              ORDER BY created_at DESC
              LIMIT 1
          )
        ''',
        (start_date, user_id, user_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'Period logged successfully'}), 200


@app.route('/api/history', methods=['GET'])
def api_history():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        '''
        SELECT
            c.created_at as date,
            c.last_period_date,
            c.cycle_length,
            c.cycle_variation,
            s.symptom_score,
            p.prediction_result as saved_prediction
        FROM cycles c
        LEFT JOIN symptoms s ON c.user_id = s.user_id
            AND DATE(c.created_at) = DATE(s.created_at)
        LEFT JOIN predictions p ON p.id = (
            SELECT id
            FROM predictions
            WHERE cycle_id = c.id
            ORDER BY created_at DESC
            LIMIT 1
        )
        WHERE c.user_id = ?
        ORDER BY c.created_at DESC
        LIMIT 10
        ''',
        (user_id,)
    )

    rows = cursor.fetchall()
    records = []
    cycle_lengths = []
    symptom_scores = []
    irregular_count = 0

    for row in rows:
        phase_info = detect_cycle_phase(row['last_period_date'], row['cycle_length'])
        prediction = row['saved_prediction'] or 'Unknown'
        if prediction == 'Unknown' and row['cycle_variation'] is not None:
            prediction = classify_irregularity(row['cycle_length'], row['cycle_variation'])

        cycle_lengths.append(row['cycle_length'])
        symptom_scores.append(row['symptom_score'] if row['symptom_score'] else 0)
        if prediction != 'Regular':
            irregular_count += 1

        records.append({
            'date': row['date'],
            'cycle_length': row['cycle_length'],
            'cycle_variation': row['cycle_variation'] if row['cycle_variation'] is not None else 0,
            'symptom_score': row['symptom_score'] if row['symptom_score'] else 0,
            'phase': phase_info['phase'],
            'prediction': prediction
        })

    conn.close()

    summary = {
        'total_records': len(records),
        'average_cycle_length': round(mean(cycle_lengths), 1) if cycle_lengths else None,
        'average_symptom_score': round(mean(symptom_scores), 1) if symptom_scores else None,
        'regularity_rate': round(((len(records) - irregular_count) / len(records)) * 100, 1) if records else None
    }

    insights = []
    if summary['average_cycle_length'] is not None:
        insights.append(f"Your average recorded cycle length is {summary['average_cycle_length']} days.")
    if summary['regularity_rate'] is not None:
        if summary['regularity_rate'] >= 70:
            insights.append('Most of your recent records look fairly regular.')
        else:
            insights.append('Your recent records show noticeable irregularity, so trend tracking is especially useful.')
    if len(cycle_lengths) >= 2:
        cycle_range = max(cycle_lengths) - min(cycle_lengths)
        insights.append(f"Recent cycle length range is {cycle_range} days.")

    return jsonify({'records': records, 'summary': summary, 'insights': insights}), 200


if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG', '').lower() == 'true', port=5000)
