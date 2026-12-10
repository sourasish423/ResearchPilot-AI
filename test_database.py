from database import initialize_database, get_research

initialize_database()

print("Database initialized successfully!")

history = get_research()

for record in history:
    print(record)