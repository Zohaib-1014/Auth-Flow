from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from routers import router
from database.database import Base, engine
from startup.admin_seed import create_default_admin
import os

# Create all tables first
Base.metadata.create_all(bind=engine)

# Then create default admin
create_default_admin()

# Initialize FastAPI app
app = FastAPI(
    title="Auth System",
    description="Authentication endpoints for users and admins",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS to allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Include authentication routers
app.include_router(router.router)

# Serve static files (if you have CSS/JS in separate files)
# Create a 'static' folder in your project root if needed
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve the index.html file at root
@app.get("/")
async def serve_frontend():
    # Make sure index.html is in the same directory as main.py
    # or adjust the path accordingly
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    else:
        return {
            "message": "Frontend not found. Please place index.html in the project root.",
            "api_docs": "/docs",
            "api_redoc": "/redoc"
        }

