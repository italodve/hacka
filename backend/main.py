import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import json
import asyncio

from handlers.curl_handler import CurlRequestHandler
from models.schemas import RequestMessage, ResponseMessage

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(title="Curl Request App")

# Initialize the curl handler
curl_handler = CurlRequestHandler()

# Mount static files
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")


@app.get("/")
async def root():
    """Serve the main HTML page"""
    html_file = Path(__file__).parent.parent / "frontend" / "index.html"
    if html_file.exists():
        return FileResponse(str(html_file), media_type="text/html")
    return {"message": "Frontend not found"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for handling curl requests in real-time"""
    await websocket.accept()
    logger.info("Client connected")

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()

            try:
                # Parse the incoming message
                request = RequestMessage(**json.loads(data))
                logger.info(f"Received request: {request.command}")

                # Send status message
                await websocket.send_json({
                    "type": "status",
                    "message": "Processing your request..."
                })

                # Process the request
                result = await curl_handler.execute_request(request.command)

                # Send the response
                response = ResponseMessage(
                    type="response",
                    status_code=result.get("status_code"),
                    headers=result.get("headers", {}),
                    body=result.get("body", ""),
                    error=result.get("error")
                )

                await websocket.send_json(response.model_dump())

            except json.JSONDecodeError:
                error_response = ResponseMessage(
                    type="error",
                    error="Invalid JSON format"
                )
                await websocket.send_json(error_response.model_dump())

            except Exception as e:
                logger.error(f"Error processing request: {str(e)}")
                error_response = ResponseMessage(
                    type="error",
                    error=f"Error: {str(e)}"
                )
                await websocket.send_json(error_response.model_dump())

    except WebSocketDisconnect:
        logger.info("Client disconnected")


@app.on_event("startup")
async def startup_event():
    logger.info("Application started")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutdown")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )
