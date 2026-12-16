-- Users Table
CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Journal / Sentiment Entries Table
CREATE TABLE IF NOT EXISTS journal_entries (
    -- Add emotion columns to existing databases
ALTER TABLE journal_entries
ADD COLUMN IF NOT EXISTS emotion_anger NUMERIC(6, 5),
ADD COLUMN IF NOT EXISTS emotion_fear NUMERIC(6, 5),
ADD COLUMN IF NOT EXISTS emotion_joy NUMERIC(6, 5),
ADD COLUMN IF NOT EXISTS emotion_love NUMERIC(6, 5),
ADD COLUMN IF NOT EXISTS emotion_sadness NUMERIC(6, 5),
ADD COLUMN IF NOT EXISTS emotion_surprise NUMERIC(6, 5);
    entry_id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    original_text TEXT NOT NULL,
    input_type VARCHAR(20) NOT NULL,
    row_number INT,
    --VADER sentiment scores
    sentiment VARCHAR(20) NOT NULL,
    positive_score NUMERIC(5, 4) NOT NULL,
    negative_score NUMERIC(5, 4) NOT NULL,
    neutral_score NUMERIC(5, 4) NOT NULL,
    compound_score NUMERIC(5, 4) NOT NULL,
      -- DistilBERT emotion scores
    emotion_anger NUMERIC(6, 5),
    emotion_fear NUMERIC(6, 5),
    emotion_joy NUMERIC(6, 5),
    emotion_love NUMERIC(6, 5),
    emotion_sadness NUMERIC(6, 5),
    emotion_surprise NUMERIC(6, 5), 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public';

SELECT
    entry_id,
    user_id,
    original_text,
    sentiment,
    compound_score,
    created_at
FROM journal_entries
ORDER BY created_at DESC;

SELECT
    u.user_id,
    u.full_name,
    u.email,
    j.entry_id,
    j.original_text,
    j.sentiment,
    j.compound_score,
    j.created_at
FROM users AS u
LEFT JOIN journal_entries AS j
    ON u.user_id = j.user_id
ORDER BY u.user_id, j.created_at DESC;

SELECT
    entry_id,
    original_text,
    sentiment,
    emotion_anger,
    emotion_fear,
    emotion_joy,
    emotion_love,
    emotion_sadness,
    emotion_surprise,
    created_at
FROM journal_entries
ORDER BY created_at DESC
LIMIT 5;