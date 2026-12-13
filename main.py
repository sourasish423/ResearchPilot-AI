import re
from ollama import chat
from calculator import add, multiply
from web_tools import web_search
from web_reader import read_webpage
from urllib.parse import urlparse, parse_qsl, urlencode, urlunparse
from database import initialize_database,save_research, get_research,search_research

initialize_database()

def normalize_url(url):
    parsed = urlparse(url)

    query = [
        (key, value)
        for key, value in parse_qsl(parsed.query)
        if not key.lower().startswith("utm_")
    ]

    normalized = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        urlencode(query),
        ""
    ))

    return normalized

def is_valid_url(url):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False

    blocked_extensions = (
        ".pdf",
        ".jpg",
        ".jpeg",
        ".png",
        ".zip",
        ".doc",
        ".docx"
    )

    if parsed.path.lower().endswith(blocked_extensions):
        return False

    return True#tells Python the URL is suitable.


def is_relevant_result(search_result, query):
    title = search_result.get("title", "").lower()
    snippet = search_result.get("body", "").lower()

    query_words = query.lower().split()

    text = title + " " + snippet

    matching_words = sum(
        1 for word in query_words
        if word in text
    )

    required_matches=min(2,len(query_words))
    return matching_words >= required_matches
    #requires 2 matching words for queries with2 or more words but only 1 for a single word query



# Define available tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "Add two numbers together",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "integer"},
                    "b": {"type": "integer"}
                },
                "required": ["a", "b"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "multiply",
            "description": "Multiply two numbers together",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "integer"},
                    "b": {"type": "integer"}
                },
                "required": ["a", "b"]
            }
        }
    },
        {
        "type": "function",
        "function": {
            "name": "web_search",#tells Llama the tool's name.
            "description": "Search the internet for a user's research question. Use this tool first for factual research. Returns search results containing titles, URLs and snippets. Never invent URLs.",#tells Llama when this tool is useful.
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {#the argument the function expects.
                        "type": "string",#the search query must be text.
                        "description": "The topic or question to search for"#Llama must provide a query.
                    }
                },
                "required": ["query"]
            }
        }
    },

        

]
research_tools = [tools[2]]
def run_research(user_query):
    messages = [
        {

            "role": "system",
            "content": (

                "You are an evidence-based research assistant. "
                "Answer the user's original question directly. "
                "Use only the retrieved webpage content provided in this conversation "
                "as factual evidence. "
                "Do not use pretrained knowledge to fill gaps. "
                "Adapt your answer structure to the question. "
                "For comparisons, compare relevant points. "
                "For explanations, explain the topic clearly. "
                "Every factual claim must have an inline citation "
                "using the correct source ID, such as [1]. "
                "Only cite sources that support the claim. "
                "Never invent facts, model names, prices, dates, or citations. "
                "If the sources do not provide enough information, say so. "
                "If sources conflict, explain the conflict. "
                "Do not generate a separate Sources list or URLs."
            )
            
        },
        {
            "role": "user",
            "content": user_query
        }
    ]

    response = chat(
        model="llama3.2",
        messages=messages,
        tools=research_tools
    )


    available_tools={
        "add":add,
        "multiply":multiply,
        "web_search": web_search,
        

    }


    def execute_tool(tool_call):
        function_name = tool_call.function.name #getting the function name from llm which it wants to execute
        
        # Validate function name
        if function_name not in available_tools:
            raise ValueError(
                f"Unknown tool: {function_name}"
            )
        
        arguments = tool_call.function.arguments #getting the arguments which needs to be passed to python for execution
        function = available_tools[function_name]#getting the fn name
        if function_name in ["add", "multiply"]:
            arguments = {
            key: int(value) if isinstance(value, str) else value
            for key, value in arguments.items()
            }
        
        
        result = function(**arguments)

        return result
        


    #execute each requested tool
    sources = []
    print("Sources list initialized:", sources)
    search_failed = False
    search_performed=False
    while response.message.tool_calls:#Check whether Llama has requested a tool.

        messages.append(response.message)

        for tool_call in response.message.tool_calls:

            print("Tool requested:", tool_call.function.name)
            print("Arguments:", tool_call.function.arguments)

            if tool_call.function.name == "web_search":
            

                if search_performed:
                    print("Search already performed. Skipping another search.")
                    result = [{"error": "A web search has already been performed for this question."}]

                else:
                    search_performed = True
                    result = execute_tool(tool_call)

            else:
                result = execute_tool(tool_call)

            print("Actual search result:", result)
            
            if tool_call.function.name == "web_search":
                if not result or "error" in result[0]:
                    print("No search results found. Please try another query.")
                    search_failed = True
                    break

            messages.append({
                "role": "tool",
                "tool_name": tool_call.function.name,
                "content": "Search completed. Retrieved webpage content will be provided separately."
            })

            if tool_call.function.name == "web_search":
                sources_read=0
                seen_urls = set()
                for search_result in result:
                    if sources_read == 3:
                        break
                    article_url=search_result.get("href")

                    if not article_url:#This prevents your program from trying to read a webpage without a URL.
                        continue
                    
                    if not is_valid_url(article_url):#Checks whether it ends with a blocked file extension.
                        continue

                    if not is_relevant_result(search_result, user_query):
                        print("Skipping irrelevant result:", search_result.get("title"))
                        continue

                    normalized_url = normalize_url(article_url)
                    if normalized_url in seen_urls:#checks whether Python has encountered this URL before.
                        continue#If it doesn't exist, Python continues executing the code.
                    seen_urls.add(normalized_url)#keeps a record so in future it can be skipped


                    article_title=search_result.get("title","untitled source")#"Untitled source", is a default value.If DDGS doesn't provide a title, Python uses that default instead.

                
                    print("\nReading webpage:", article_title)
                    print("URL:", article_url)
    #Without error handling, a failure on Source 2 could stop the entire program.
                    try:
                        page_content=read_webpage(article_url)
                    
                    except Exception as e:
                        print(f"Unable to read webpage: {e}")
                        continue

                    if not page_content.strip():
                        print("No readable content. Skipping this source.")
                        continue #his prevents empty webpage content from being treated as useful research evidence.
                    
                    source_id = len(sources) + 1#If one source has already been stored, the next ID becomes 2.
                    messages.append({
                        "role": "user",
                        "content": (
                            f"Source ID: [{source_id}]\n"
                            f"Source: {article_title}\n"
                            f"URL: {article_url}\n\n"
                            f"{page_content}"
                            )
                        })
                                                        
                    sources_read += 1

                    sources.append({
                        "id": source_id,
                        "title": article_title,
                        "url": article_url
                    })
                                
                if not sources:
                    print("No webpages could be retrieved. Research cancelled.")
                    search_failed = True
                    break
        if search_failed:
            break

        messages.append({
            "role": "user",
            "content": (

                f"Original research question: {user_query}\n\n"
                "Answer this question directly and clearly. "
                "Use the retrieved webpages as your evidence. "
                "Support factual claims with accurate source citations. "
                "Do not make unsupported assumptions. "
                "Do not invent information. "
                "If the evidence is insufficient, clearly explain what is missing. "
                "Use headings or bullet points when they improve readability."
            )
        })


        active_tools = []       
        response = chat(
        model="llama3.2",
        messages=messages,
        tools=active_tools
        )

    if search_failed:

        return{
            "answer":None,
            "sources":sources
        }
    answer = response.message.content

    cited_ids = {
        int(i) for i in re.findall(r"\[(\d+)\]", answer)
    }

    available_ids = {
        source["id"] for source in sources
    }

    invalid_ids = cited_ids - available_ids

    if not cited_ids or invalid_ids:
        print("Citation validation failed.")

        if invalid_ids:
            print("Invalid citation IDs:", invalid_ids)

        return {
            "answer": (
                "Research could not produce a properly cited answer. "
                "Please try again."
            ),
            "sources": sources
        }

    save_research(user_query, answer)

    print(answer)

    if sources:
        print("\nSources:")

        for source in sources:
            print(f"[{source['id']}] {source['title']}")
            print(source['url'])
    return {
        "answer":answer,
        "sources":sources
    }
           

def main():
    print("1. New Research")
    print("2. Search Previous Searches")

    choice = input("Choose an option: ")

    if choice == "2":
        keyword = input("Enter a keyword to search your history: ")
        results = search_research(keyword)

        for record in results:
            print("\nResearch ID:", record[0])
            print("Question:", record[1])
            print("Answer:", record[2])

        if not results:
            print("No previous research found.")

    else:
        user_query = input("What would you like to research? ")
        run_research(user_query)


if __name__ == "__main__":
    main()         #Only execute the terminal menu when main.py is run directly.


# function_name = "multiply"

# function = available_tools[function_name]

# result = function(100, 50)

# print(result)
#.venv\Scripts\activate