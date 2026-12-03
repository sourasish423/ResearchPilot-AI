import sqlite3

connection=sqlite3.connect("researchpilot.db")

cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS research ( 
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL,
        answer TEXT NOT NULL
    )
""")
#creates a table
#stores id value and automatic increment the next ID
#Stores question and doesnt allow null values
#Stores answers and doesnt allow null values

def save_research(question, answer):
    connection = sqlite3.connect("researchpilot.db")
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO research (question, answer) VALUES (?, ?)",
        (question, answer)
    )

    connection.commit()
    connection.close()