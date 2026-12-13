
from ddgs import DDGS
import time


def web_search(query: str):

    # Try the search up to 3 times
    for attempt in range(1, 4):

        try:
            with DDGS() as ddgs:
                results = list(
                    ddgs.text(
                        query,
                        max_results=5,
                        backend="auto"
                    )
                )

            if results:
                print(f"Search successful on attempt {attempt}")
                return results

            print(f"No results on attempt {attempt}")

        except Exception as e:
            print(f"Search attempt {attempt} failed: {e}")

        # Wait before trying again
        if attempt < 3:
            time.sleep(2)

    return [{"error": "Search failed after 3 attempts."}]
