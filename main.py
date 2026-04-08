import uvicorn
from pipeline import process 
from db import run_query
from typing import Optional
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import FastAPI, HTTPException, Request
from chat_history import get_all_messages, clear_history

app = FastAPI()

class QuestionRequest(BaseModel):
    question: str

class QuestionResponse(BaseModel):
    question: str
    sql: str 
    answer: str
    chart: Optional[str] = None
    chart_type: Optional[str] = None


app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(name="index.html", request=request)


@app.post("/chat", response_model=QuestionResponse)
def chat_response(request : QuestionRequest):
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )
    try:
        response = process(request.question)
        return QuestionResponse(
            question=response["question"],
            sql=response["sql"],
            answer=response["answer"],
            chart=response["chart"],
            chart_type=response["chart_type"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline error: {str(e)}"
        )


@app.get("/flower")
def get_flower():
    try:
        rows = run_query("SELECT * FROM flowers")
        return {"data": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/customer")
def get_customers():
    try:
        rows = run_query("SELECT * FROM customers")
        return {"data": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@app.get("/order")
def get_orders():
    try:
        rows = run_query("SELECT * FROM orders")
        return {"data": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@app.get("/history")
def get_history():
    try:
        messages = get_all_messages()
        return {"messages": messages}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/history/clear")
def clear_chat_history():
    success = clear_history()
    if success:
        return {"success": True, "message": "Chat history cleared"}
    raise HTTPException(status_code=500, detail="Failed to clear history")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)