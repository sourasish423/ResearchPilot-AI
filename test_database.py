from database import get_research

history = get_research()

for record in history:
    print(record)

if not history:
    print("Research history is empty!")