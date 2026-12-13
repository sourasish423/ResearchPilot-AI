
from web_tools import web_search
from web_reader import read_webpage

print("Starting research test...")

results = web_search("Virat Kohli career achievements")

print("\nSearch results received:", len(results))

if results and results[0].get("error"):
    print("Search error:", results[0]["error"])

else:
    successful = 0
    failed = 0

    for index, result in enumerate(results[:5], start=1):

        print(f"\n--- Result {index} ---")
        print("Title:", result.get("title"))
        print("URL:", result.get("href"))

        try:
            content = read_webpage(result["href"])

            if content:
                print("Extracted content:")
                print(content[:500])
                successful += 1
            else:
                print("No content extracted.")
                failed += 1

        except Exception as e:
            print("Page reading failed:", e)
            failed += 1

    print("\n--- Test Summary ---")
    print("Successful pages:", successful)
    print("Failed pages:", failed)

print("\nTest finished.")
