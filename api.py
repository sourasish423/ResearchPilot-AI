from fastapi import FastAPI

app=FastAPI(title="ResearchPilot AI")

@app.get("/health")
def health_check():
    return{
        "status":"Healthy",
        "message":"ResearchPilot API is running"
    }

from pydantic import BaseModel #This lets FastAPI define and validate the data it expects from users.
from main import run_research

class ResearchRequest(BaseModel):
    question:str# the user must enter string type question

@app.post("/research")
def research(request: ResearchRequest):#this takes the question
    result = run_research(request.question)#sending the q to the research func
    return result#sending the research result back to the API caller means the answer from the llm