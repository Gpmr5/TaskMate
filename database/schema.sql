CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL
        CHECK (length(trim(title)) > 0),

    description TEXT NOT NULL DEFAULT '',

    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'completed')),

    created_at TEXT NOT NULL
        DEFAULT (datetime('now')),

    due_date TEXT DEFAULT NULL,
    updated_at TEXT DEFAULT NULL,
    scheduled_at TEXT DEFAULT NULL,
    schedule_executed INTEGER NOT NULL DEFAULT 0
    CHECK (schedule_executed IN (0, 1)),
    reminder_minutes INTEGER NOT NULL DEFAULT 0,
    reminder_sent INTEGER NOT NULL DEFAULT 0
    CHECK (reminder_sent IN (0, 1)),
    overdue_notified INTEGER NOT NULL DEFAULT 0
    CHECK (overdue_notified IN (0, 1))
);