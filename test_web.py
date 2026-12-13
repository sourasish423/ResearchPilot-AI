
from web_tools import web_search

query = "Virat Kohli career achievements"


results = web_search(query)

for index, result in enumerate(results, start=1):
    print(f"\nResult {index}")
    print("Title:", result.get("title"))
    print("URL:", result.get("href"))
    print("Snippet:", result.get("body"))
