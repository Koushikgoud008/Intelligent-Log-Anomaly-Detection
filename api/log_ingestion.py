import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Log Ingestion Service")

# Initialize Supabase
url: str = os.getenv("SUPABASE_URL")
key: str = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(url, key)

class LogEntry(BaseModel):
    timestamp: str
    service: str
    location: str
    level: str
    message: str

@app.post("/ingest")
async def ingest_log(log: LogEntry):
    try:
        # Convert Pydantic model to dictionary
        data = log.model_dump()
        
        # Insert into Supabase 'logs' table
        response = supabase.table("logs").insert(data).execute()
        
        return {"status": "success", "data": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8082)