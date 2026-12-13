import sqlite3

def initialize_database():
    connection = sqlite3.connect("researchpilot.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS research (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL
        )
    """)

    connection.commit()#commit the transaction
    connection.close()#closed the transaction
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

def get_research():
    connection=sqlite3.connect("researchpilot.db")
    cursor=connection.cursor()

    cursor.execute("SELECT * FROM research")

    records=cursor.fetchall()
    print("Total records retrieved:", len(records))
    connection.close()

    return records
    
# Connect to your database.
# Execute a SELECT query.
# Retrieve all saved research records.
# Close the connection.
# Return the records to your Python program.

def clear_research():
    connection = sqlite3.connect("researchpilot.db")
    cursor = connection.cursor()

    cursor.execute("DELETE FROM research")

    connection.commit()
    connection.close()

def search_research(keyword):
    connection = sqlite3.connect("researchpilot.db")
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM research WHERE question LIKE ?",#the ? is a placeholder for the keyword
        (f"%{keyword}%",)
    )

    results = cursor.fetchall()

    connection.close()

    return results
