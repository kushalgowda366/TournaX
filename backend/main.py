from fastapi import FastAPI

app = FastAPI(
    title="TournaX API",
    description="Sports Tournament Management System",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to TournaX!"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }