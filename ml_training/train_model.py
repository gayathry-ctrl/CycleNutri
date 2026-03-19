import os
import pickle
import sqlite3
import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.irregularity_classifier import classify_irregularity


def calculate_cycle_variation(user_cycles):
    if len(user_cycles) < 2:
        return 0
    return int(np.std(user_cycles))


def map_symptom_external(symptom):
    symptom_map = {
        'Cramps': 3,
        'Bloating': 2,
        'Mood Swings': 2,
        'Fatigue': 2,
        'Headache': 2
    }
    raw = symptom_map.get(symptom, 1)
    return round((raw / 3) * 10, 1)


def calculate_lifestyle_external(stress, exercise, sleep, bmi):
    score = 0

    if 7 <= sleep <= 9:
        score += 30
    elif 6 <= sleep < 7:
        score += 20
    elif 5 <= sleep < 6:
        score += 10

    exercise_map = {'High': 25, 'Moderate': 15, 'Low': 5}
    score += exercise_map.get(exercise, 0)

    stress_score = max(0, 25 - ((stress - 1) * 6))
    score += stress_score

    if 18.5 <= bmi <= 24.9:
        score += 20
    elif 25 <= bmi <= 29.9:
        score += 10
    elif 17 <= bmi < 18.5 or 30 <= bmi <= 35:
        score += 5

    return min(100, score)


def build_external_labels(cycle_length, variation):
    return classify_irregularity(cycle_length, variation)


def process_external_data():
    print('   Reading external CSV...')
    file_path = 'ml_training/menstrual_cycle_dataset_with_factors.csv'
    if not os.path.exists(file_path):
        file_path = 'menstrual_cycle_dataset_with_factors.csv'

    df = pd.read_csv(file_path)
    processed = []

    for user_id in df['User ID'].unique():
        user_data = df[df['User ID'] == user_id]
        age = user_data['Age'].iloc[0]
        bmi = user_data['BMI'].iloc[0]
        cycle_lengths = user_data['Cycle Length'].tolist()
        variation = calculate_cycle_variation(cycle_lengths)

        for _, row in user_data.iterrows():
            symptom_score = map_symptom_external(row['Symptoms'])
            lifestyle_score = calculate_lifestyle_external(
                row['Stress Level'],
                row['Exercise Frequency'],
                row['Sleep Hours'],
                row['BMI']
            )
            irregularity = build_external_labels(row['Cycle Length'], variation)

            processed.append({
                'cycle_length': row['Cycle Length'],
                'cycle_variation': variation,
                'symptom_score': symptom_score,
                'lifestyle_score': lifestyle_score,
                'age': age,
                'bmi': bmi,
                'irregularity': irregularity
            })

    return pd.DataFrame(processed)


def get_user_data():
    db_path = 'database/cyclenutri.db'
    if not os.path.exists(db_path):
        return None

    conn = sqlite3.connect(db_path)
    query = """
    SELECT 
        c.cycle_length,
        c.cycle_variation,
        s.symptom_score,
        l.lifestyle_score,
        u.age,
        u.bmi,
        p.prediction_result as irregularity
    FROM cycles c
    JOIN symptoms s ON c.user_id = s.user_id 
        AND s.created_at = (
            SELECT MAX(created_at) 
            FROM symptoms 
            WHERE user_id = c.user_id
        )
    JOIN lifestyle l ON c.user_id = l.user_id
        AND l.created_at = (
            SELECT MAX(created_at) 
            FROM lifestyle 
            WHERE user_id = c.user_id
        )
    JOIN users u ON c.user_id = u.id
    JOIN predictions p ON c.id = p.cycle_id
    WHERE p.prediction_result IS NOT NULL
        AND c.cycle_variation IS NOT NULL
        AND u.age IS NOT NULL
        AND u.bmi IS NOT NULL
    """

    try:
        user_df = pd.read_sql_query(query, conn)
        conn.close()

        if len(user_df) > 0:
            user_df['symptom_score'] = (user_df['symptom_score'] / 48) * 10
            user_df['symptom_score'] = user_df['symptom_score'].round(1)
            print(f'   Found {len(user_df)} user records')

        return user_df
    except Exception as e:
        print(f'   Error reading user data: {e}')
        conn.close()
        return None


def train_model():
    print('=' * 60)
    print('TRAINING IRREGULARITY PREDICTION MODEL')
    print('=' * 60)

    print('\n[1/7] Processing external dataset...')
    external_df = process_external_data()
    print(f'      {len(external_df)} records from CSV')

    print('\n[2/7] Fetching user data from database...')
    user_df = get_user_data()

    print('\n[3/7] Combining datasets...')
    if user_df is not None and len(user_df) > 0:
        combined_df = pd.concat([external_df, user_df], ignore_index=True)
        print(f'      Combined: {len(external_df)} external + {len(user_df)} user = {len(combined_df)} total')
    else:
        combined_df = external_df
        print('      Using only external data (no user data yet)')

    print('\n[4/7] Data distribution:')
    print(combined_df['irregularity'].value_counts())

    print('\n[5/7] Preparing features...')
    X = combined_df[['cycle_length', 'cycle_variation', 'symptom_score', 'lifestyle_score', 'age', 'bmi']]
    y = combined_df['irregularity']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f'      Training: {len(X_train)} | Testing: {len(X_test)}')

    print('\n[6/7] Training Random Forest model...')
    model = RandomForestClassifier(
        n_estimators=250,
        max_depth=8,
        min_samples_leaf=4,
        class_weight='balanced',
        random_state=42
    )
    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)
    print(f'      Accuracy: {accuracy * 100:.2f}%')
    print(classification_report(y_test, model.predict(X_test)))

    print('\n[7/7] Saving model...')
    os.makedirs('ml_training', exist_ok=True)
    with open('ml_training/model.pkl', 'wb') as f:
        pickle.dump(model, f)
    print('      Saved to: ml_training/model.pkl')

    print('\n' + '=' * 60)
    print('TRAINING COMPLETE!')
    print('=' * 60)


if __name__ == '__main__':
    train_model()
