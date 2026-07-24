from typing import Any, Dict
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

def success_response(message: str = "success", data: Any = None):
    content: Dict[str, Any] = {
        "code": 200,
        "message": message,
        "data": data
    }
    encoded_content: Dict[str, Any] = jsonable_encoder(content)
    return JSONResponse(content=encoded_content)