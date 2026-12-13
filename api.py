from fastapi import FastAPI
from pydantic import BaseModel #This lets FastAPI define and validate the data it expects from users.
from main import run_research
from database import get_research,search_research

app=FastAPI(title="ResearchPilot AI")

@app.get("/health")
def health_check():
    return{
        "status":"Healthy",
        "message":"ResearchPilot API is running"
    }



class ResearchRequest(BaseModel):
    question:str# the user must enter string type question


@app.get("/history")
def research_history():
    records=get_research()#retrieves saved records from SQLite.
    history=[]

    for record in records:
        history.append({
             "id": record[0],
             "question": record[1],
             "answer": record[2]
        }
        )

    return history




@app.get("/history/search")
def search_history(keyword:str):
    records=search_research(keyword)

    history=[]
    for record in records:
        history.append({
            "id": record[0],
            "question": record[1],
            "answer": record[2]
        })

    return history



@app.post("/research")
def research(request: ResearchRequest):#this takes the question
    result = run_research(request.question)#sending the q to the research func
    return result#sending the research result back to the API caller means the answer from the llm