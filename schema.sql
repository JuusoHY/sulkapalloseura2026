PRAGMA foreign_keys = ON;

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE announcements (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    title TEXT NOT NULL,
    location TEXT NOT NULL,
    play_date TEXT NOT NULL,
    play_time TEXT NOT NULL,
    players_needed INTEGER NOT NULL CHECK (players_needed BETWEEN 1 AND 20),
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_announcements_date ON announcements(play_date, play_time);
