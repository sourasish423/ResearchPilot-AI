from database import search_research

results = search_research("machine learning")

for record in results:
    print(record)