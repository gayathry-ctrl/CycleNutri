-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    age INTEGER,
    bmi REAL,
    height REAL,
    weight REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Period logs table (NEW - tracks all periods)
CREATE TABLE IF NOT EXISTS period_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    duration INTEGER,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Cycles table (keeps latest cycle info)
CREATE TABLE IF NOT EXISTS cycles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    last_period_date DATE NOT NULL,
    cycle_length INTEGER NOT NULL,
    period_duration INTEGER NOT NULL,
    cycle_variation INTEGER,
    user_reported_regularity TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Symptoms table
CREATE TABLE IF NOT EXISTS symptoms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    cramps INTEGER DEFAULT 0,
    bloating INTEGER DEFAULT 0,
    fatigue INTEGER DEFAULT 0,
    headache INTEGER DEFAULT 0,
    acne INTEGER DEFAULT 0,
    breast_tenderness INTEGER DEFAULT 0,
    back_pain INTEGER DEFAULT 0,
    nausea INTEGER DEFAULT 0,
    dizziness INTEGER DEFAULT 0,
    joint_pain INTEGER DEFAULT 0,
    mood_swings INTEGER DEFAULT 0,
    anxiety INTEGER DEFAULT 0,
    irritability INTEGER DEFAULT 0,
    depression INTEGER DEFAULT 0,
    insomnia INTEGER DEFAULT 0,
    excessive_sleepiness INTEGER DEFAULT 0,
    cravings TEXT,
    symptom_score INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Lifestyle table
CREATE TABLE IF NOT EXISTS lifestyle (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    sleep_hours REAL NOT NULL,
    exercise INTEGER NOT NULL,
    stress INTEGER NOT NULL,
    water_intake INTEGER NOT NULL,
    diet_type TEXT NOT NULL,
    caffeine INTEGER DEFAULT 0,
    alcohol INTEGER DEFAULT 0,
    lifestyle_score INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Predictions table
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    cycle_id INTEGER NOT NULL,
    prediction_result TEXT NOT NULL,
    cycle_phase TEXT NOT NULL,
    confidence REAL,
    irregularity_score INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (cycle_id) REFERENCES cycles(id) ON DELETE CASCADE
);

-- Nutrition logs table
CREATE TABLE IF NOT EXISTS nutrition_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    cycle_phase TEXT NOT NULL,
    recommendations TEXT NOT NULL,
    alternatives TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_user_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_period_logs_user ON period_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_period_logs_date ON period_logs(start_date);
CREATE INDEX IF NOT EXISTS idx_cycles_user ON cycles(user_id);
CREATE INDEX IF NOT EXISTS idx_symptoms_user ON symptoms(user_id);
CREATE INDEX IF NOT EXISTS idx_lifestyle_user ON lifestyle(user_id);
CREATE INDEX IF NOT EXISTS idx_predictions_user ON predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_nutrition_user ON nutrition_logs(user_id);