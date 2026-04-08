import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from groq import Groq
from schema_indexing import get_chroma_collection
from db import run_query
from chart_generator import generate_chart
from intent_router import get_intent, generate_chart_config
from chat_history import save_message, get_recent_messages

load_dotenv()

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
llm = Groq(api_key=os.getenv("GROQ_API_KEY"))
collection = get_chroma_collection()

GROQ_MODEL = "llama-3.3-70b-versatile"

def retrieve_schemas(question: str):
    vector  = embedding_model.encode(question).tolist()
    results = collection.query(
        query_embeddings=[vector],
        n_results=2
    )
    return "\n\n".join(results["documents"][0])


def build_context_messages(question: str, schema_context: str, system_prompt: str) -> list:
    """
    Builds the full message list for Groq including:
    - system prompt
    - last 5 messages from chat history
    - current question
    """
    messages = [{"role": "system", "content": system_prompt}]

    history = get_recent_messages(limit=5)
    for msg in history:
        role = "user" if msg["role"] == "user" else "assistant"
        messages.append({"role": role, "content": msg["content"]})

    messages.append({"role": "user", "content": question})
    return messages


def generate_sql(question: str, schema_context: str) -> str:
    system_prompt = f"""You are a PostgreSQL expert.
Using ONLY the tables and columns defined in the schema below,
write a single valid PostgreSQL SELECT query to answer the question.

Rules:
- Return ONLY the raw SQL query, nothing else
- No explanations, no markdown, no code blocks
- Do not use tables or columns not in the schema
- Always use lowercase for table and column names
- For date filtering use DATE(order_date) = CURRENT_DATE

Schema:
{schema_context}"""

    messages = build_context_messages(question, schema_context, system_prompt)

    response = llm.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0
    )
    return response.choices[0].message.content.strip()


def generate_answer(question: str, sql: str, results) -> str:
    results_text = "\n".join([str(row) for row in results]) if results else "No data found."

    system_prompt = f"""You are a helpful flower shop assistant.
Answer the user's question naturally and clearly based on the results.
Do not mention SQL or databases in your answer.
If there are no results, politely say nothing was found.

Database results:
{results_text}"""

    messages = build_context_messages(question, "", system_prompt)

    response = llm.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.5
    )
    return response.choices[0].message.content.strip()


def ask(question: str) -> dict:
    schema_context = retrieve_schemas(question)
    sql            = generate_sql(question, schema_context)
    results        = run_query(sql)
    answer         = generate_answer(question, sql, results)

    save_message("user", question)
    save_message("bot",  answer)

    return {
        "question":   question,
        "sql":        sql,
        "results":    results,
        "answer":     answer,
        "chart":      None,
        "chart_type": None
    }

def ask_with_chart(question: str) -> dict:
    schema_context = retrieve_schemas(question)

    try:
        config = generate_chart_config(question, schema_context)
    except Exception as e:
        print(f"Chart config error: {e}")
        return ask(question)

    sql        = config.get("sql", "")
    chart_type = config.get("chart_type", "bar")
    x_column   = config.get("x_column", "")
    y_column   = config.get("y_column", "")
    title      = config.get("title", "Chart")

    try:
        results = run_query(sql)
    except Exception as e:
        print(f"SQL error: {e}")
        return {
            "question":   question,
            "sql":        sql,
            "results":    [],
            "answer":     "I had trouble fetching data for the chart.",
            "chart":      None,
            "chart_type": None
        }

    if not results:
        return {
            "question":   question,
            "sql":        sql,
            "results":    [],
            "answer":     "No data found to generate the chart.",
            "chart":      None,
            "chart_type": None
        }

    try:
        chart_base64 = generate_chart(
            chart_type=chart_type,
            data=results,
            x_column=x_column,
            y_column=y_column,
            title=title
        )
    except Exception as e:
        print(f"Chart generation error: {e}")
        chart_base64 = None

    answer = generate_answer(question, sql, results)

    save_message("user", question)
    save_message("bot",  answer, graph_data=chart_base64)

    return {
        "question":   question,
        "sql":        sql,
        "results":    results,
        "answer":     answer,
        "chart":      chart_base64,
        "chart_type": chart_type
    }


def process(question: str) -> dict:
    intent = get_intent(question)
    print(f"DEBUG intent: {intent}")
    if intent == "chart":
        return ask_with_chart(question)
    return ask(question)