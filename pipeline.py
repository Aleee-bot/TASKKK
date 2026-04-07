import os
from groq import Groq
from db import run_query
from dotenv import load_dotenv
from schema_indexing import get_chroma_collection
from sentence_transformers import SentenceTransformer

load_dotenv()

emebedding_model = SentenceTransformer('all-MiniLM-L6-v2')
llm = Groq(api_key = os.getenv('GROQ_API_KEY'))
collection = get_chroma_collection()
GROQ_MODEL = 'llama-3.3-70b-versatile'


def embed_question(question : str):
    vectored_question = emebedding_model.encode(question).tolist()
    return vectored_question


def retrieve_schemas(question : str):
    vectored_question = embed_question(question)
    results = collection.query(
        query_embeddings=vectored_question,
        n_results=2,
    )
    schemas = results['documents'][0]
    return "\n\n".join(schemas) 


def generate_sql(question : str, schema_context : str):
    prompt = f"""You are a PostgreSQL expert. 
Using ONLY the tables and columns defined in the schema below, 
write a single valid PostgreSQL SELECT query ONLY to answer the question.

Rules:
- Return ONLY the raw SQL query, nothing else
- No explanations, no markdown, no code blocks
- Do not use tables or columns that are not in the schema
- Always use lowercase for table and column names
- For date filtering use DATE(order_date) = CURRENT_DATE or similar

Schema:
{schema_context}

Question: {question}

SQL:"""
    
    response = llm.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0        
    )
    sql = response.choices[0].message.content.strip()
    return sql


def execute_sql(sql : str):
    results = run_query(sql)
    return results


def generate_answer(question: str, sql: str, results):
    if not results:
        results_text = "No data found."
    else:
        results_text = "\n".join([str(row) for row in results])

    prompt = f"""You are a helpful flower shop assistant.
A user asked a question. We ran a database query and got results.
Answer the user's question naturally and clearly based on the results.
Do not mention SQL or databases in your answer.
If there are no results, politely say nothing was found.

Question: {question}

Database results:
{results_text}

Answer:"""
    response = llm.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5
    )
    answer = response.choices[0].message.content.strip()
    return answer


def ask(question: str):
    schema_context = retrieve_schemas(question)
    sql = generate_sql(question, schema_context)
    results = execute_sql(sql)
    answer = generate_answer(question, sql, results)
    return {
        "question": question,
        "sql": sql,
        "results": results,
        "answer": answer
    }
