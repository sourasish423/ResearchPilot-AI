from ddgs import DDGS
import requests
import time
from urllib.parse import urljoin, urlparse


def resolve_url(url):
    """Convert search redirect URLs into actual webpage URLs."""

    if not url:
        return None

    # Convert relative URLs into complete URLs
    full_url = urljoin("https://duckduckgo.com", url)

    try:
        response = requests.get(
            full_url,
            headers={
                "User-Agent": "Mozilla/5.0"
            },
            timeout=15,
            allow_redirects=True
        )

        final_url = response.url
        parsed = urlparse(final_url)

        # Accept only complete HTTP or HTTPS webpage URLs
        if parsed.scheme in ("http", "https") and parsed.netloc:
            if "duckduckgo.com" not in parsed.netloc.lower():
                return final_url

        return None

    except requests.RequestException as e:
        print(f"Unable to resolve URL: {e}")
        return None


def web_search(query: str):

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
                resolved_results = []

                for result in results:
                    original_url = result.get("href")

                    # Keep complete URLs without unnecessary redirects
                    if original_url and original_url.startswith(("http://", "https://")):
                        final_url = original_url
                    else:
                        final_url = resolve_url(original_url)

                    if final_url:
                        result["href"] = final_url
                        resolved_results.append(result)

                if resolved_results:
                    print(
                        f"Search successful on attempt {attempt}. "
                        f"Resolved {len(resolved_results)} URLs."
                    )
                    return resolved_results

            print(f"No usable results on attempt {attempt}")

        except Exception as e:
            print(f"Search attempt {attempt} failed: {e}")

        if attempt < 3:
            time.sleep(2)

    return [{"error": "Search failed after 3 attempts."}]