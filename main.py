import os
import shutil
from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agents import extract_project_features
from debate import (
    initialize_debate,
    run_round,
    run_final_summary,
    get_debate_state,
    reset_debate
)
from rag import add_document, get_document_list, clear_documents

app = FastAPI()

# Serve frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

# Temp folder for uploaded PDFs
os.makedirs("uploads", exist_ok=True)

# Input models
class ProjectInput(BaseModel):
    project_type: str
    project_description: str

class RoundInput(BaseModel):
    round_number: int

# Routes
@app.get("/")
def read_root():
    return FileResponse("static/index.html")

@app.post("/start")
def start_debate(input: ProjectInput):
    reset_debate()
    features = extract_project_features(input.project_type, input.project_description)
    initialize_debate(input.project_type, input.project_description, features)
    return {
        "message": "Debate initialized",
        "project_type": input.project_type,
        "project_description": input.project_description,
        "features": features
    }

@app.post("/round")
def run_debate_round(input: RoundInput):
    """Run a specific round of the debate"""
    state = get_debate_state()
    
    if not state["project_type"]:
        return {"error": "No debate initialized. Call /start first."}
    
    if input.round_number < 1 or input.round_number > 3:
        return {"error": "Round number must be 1, 2, or 3."}
    
    result = run_round(input.round_number)
    return result

@app.post("/summary")
def get_summary():
    """Generate final summary after all 3 rounds"""
    state = get_debate_state()
    
    if len(state["rounds"]) < 3:
        return {"error": "Please complete all 3 rounds first."}
    
    summary = run_final_summary()
    return {"final_summary": summary}

@app.get("/state")
def get_state():
    """Get current debate state"""
    return get_debate_state()

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """Upload a PDF document to the RAG system"""
    file_path = f"uploads/{file.filename}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    chunks = add_document(file_path, file.filename)
    
    return {
        "message": f"Document uploaded successfully",
        "filename": file.filename,
        "chunks": chunks
    }

@app.get("/documents")
def list_documents():
    """List all uploaded documents"""
    return {"documents": get_document_list()}

@app.post("/reset")
def reset():
    """Reset everything"""
    reset_debate()
    clear_documents()
    # Clear uploads folder
    shutil.rmtree("uploads", ignore_errors=True)
    os.makedirs("uploads", exist_ok=True)
    return {"message": "Session reset"}