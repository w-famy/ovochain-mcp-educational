import uvicorn
from src.server import app # Assuming 'src' is a package relative to the root

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)