from typing import Annotated
from fastapi import Depends, Request

from src.data import JsonData

def get_database(request: Request) -> JsonData:
    
    db = getattr(request.app.state, "db", None)
    
    if db is None:
        db = JsonData(request.app.state.data_path)
        request.app.state.db = db
        
    return db

DatabaseDependency = Annotated[JsonData, Depends(get_database)]
