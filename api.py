from fastapi import FastAPI

app=FastAPI(title="ResearchPilot AI")

@app.get("/health")
def health_check():
    return{
        "status":"Healthy",
        "message":"ResearchPilot API is running"
    }