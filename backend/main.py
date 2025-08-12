from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from assistant import run_assistant
import threading

app = FastAPI()

# CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with ["http://localhost:5173"] in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/start-assistant")
def start_assistant():
    try:
        user_command = run_assistant()
        return {
            "status": "Assistant responded successfully",
            "user_command": user_command
        }
    except Exception as e:
        return {"status": f"Failed to start assistant: {str(e)}"}


