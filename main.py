from fastapi import FastAPI, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from pipeline import ask
from db import run_query
import uvicorn

app = FastAPI()

class QuestionRequest(BaseModel):
    question: str

class QuestionResponse(BaseModel):
    question: str
    sql: str 
    answer: str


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
        response = ask(request.question)
        return QuestionResponse(
            question=response["question"],
            sql=response["sql"],
            answer=response["answer"]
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


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)