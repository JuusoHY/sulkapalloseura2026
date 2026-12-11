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
CREATE INDEX idx_announcements_user_date
    ON announcements(user_id, play_date, play_time, id DESC);

CREATE TABLE classification_options (
    id INTEGER PRIMARY KEY,
    category TEXT NOT NULL CHECK (category IN ('venue', 'skill')),
    label TEXT NOT NULL,
    UNIQUE (category, label)
);

CREATE TABLE announcement_classifications (
    announcement_id INTEGER NOT NULL REFERENCES announcements(id) ON DELETE CASCADE,
    option_id INTEGER NOT NULL REFERENCES classification_options(id),
    PRIMARY KEY (announcement_id, option_id)
);

CREATE TABLE comments (
    id INTEGER PRIMARY KEY,
    announcement_id INTEGER NOT NULL REFERENCES announcements(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id),
    content TEXT NOT NULL CHECK (length(content) BETWEEN 1 AND 1000),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_comments_announcement ON comments(announcement_id, id);

INSERT INTO classification_options (category, label) VALUES
    ('venue', 'Kumpula UniSport'),
    ('venue', 'Otaniemi UniSport'),
    ('venue', 'Muu pelipaikka'),
    ('skill', 'Aloittelija'),
    ('skill', 'Keskitaso'),
    ('skill', 'Edistynyt');
