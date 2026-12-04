import sqlite3

connection = sqlite3.connect('database.db')

with open('schema.sql', 'w') as f:
    f.write('''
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
    ''')

print("✅ schema.sql file created!")

# Now actually create the table in the database
connection.executescript('''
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
''')

connection.commit()
connection.close()
print("✅ Database initialized successfully with 'usn' column!")
