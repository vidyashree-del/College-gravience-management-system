
    CREATE TABLE IF NOT EXISTS grievances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        usn TEXT NOT NULL,
        department TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT NOT NULL,
        location TEXT,
        photo TEXT,
        token_number INTEGER UNIQUE,
        status TEXT DEFAULT 'Pending',
        date TEXT
    );
    