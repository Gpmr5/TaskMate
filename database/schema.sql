CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL
        CHECK (length(trim(title)) > 0),

    description TEXT NOT NULL DEFAULT '',

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'completed')),

    due_date TEXT,

    created_at TEXT NOT NULL
        DEFAULT (datetime('now')),

    updated_at TEXT NOT NULL
        DEFAULT (datetime('now'))
);