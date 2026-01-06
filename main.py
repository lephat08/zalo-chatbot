from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI()

@app.middleware("http")
async def ngrok_header_check(request: Request, call_next):
    path = request.url.path

    # paths that DO NOT require the header
    excluded_paths = (
        "/health",
        "/docs",
        "/openapi.json",
    )

    # allow all /order/{order_id}
    if path.startswith("/order"):
        return await call_next(request)

    # allow exact excluded paths
    if path in excluded_paths:
        return await call_next(request)

    # enforce header for everything else
    if "ngrok-skip-browser-warning" not in request.headers:
        raise HTTPException(
            status_code=400,
            detail="ngrok-skip-browser-warning header required"
        )

    return await call_next(request)

@app.get("/order/{order_id}")
def get_order(
    order_id: str):
    response = {
        "version": "chatbot",
        "content": {
            "messages": [
                {
                    "type": "text",
                    "text": f"Đơn hàng #{order_id}",
                    "buttons": [
                        {
                            "name": "Xem chi tiết",
                            "type": "url",
                            "url": f"https://example.com/order/{order_id}"
                        }
                    ]
                }
            ]
        }
    }
    return JSONResponse(content=response)
