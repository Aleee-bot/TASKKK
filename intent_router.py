import os
import json 
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

llm = Groq(api_key=os.getenv("GROQ_API_KEY"))
GROQ_MODEL = "llama-3.3-70b-versatile"

CHART_KEYWORDS = [
    "show chart",
    "generate chart",
    "show me a chart",
    "show graph",
    "generate graph",
    "show me a graph",
    "plot",
    "visualize",
    "draw chart",
    "draw graph",
    "chart of",
    "graph of",
    "create chart",
    "create a chart",
    "create graph",
    "create a graph",
    "create me a chart",
    "create me chart",
    "create me a graph",
    "create me graph",
    "make a chart",
    "make chart",
    "make a graph",
    "make graph",
    "make me a chart",
    "make me chart",
    "pie chart",
    "bar chart",
    "line chart",
    "scatter chart",
    "scatter plot",
    "pie graph",
    "bar graph",
    "line graph",
]

def is_chart_request(question: str) -> bool:
    question_lower = question.lower()
    return any(keyword in question_lower for keyword in CHART_KEYWORDS)

def get_intent(question: str) -> str:
    if is_chart_request(question):
        return "chart"
    return "query"

# def generate_chart_config(question: str, schema_context: str) -> dict:
#     """
#     Asks Groq to decide the full chart configuration:
#     - chart_type : bar, pie, line, scatter
#     - sql        : query to fetch data
#     - x_column   : column for x axis / labels
#     - y_column   : column for y axis / values (must be numeric)
#     - title      : chart title
#     """
#     prompt = f"""You are a data visualization expert and PostgreSQL expert.
# A user wants a chart. Based on the question and schema below, decide:
# 1. The best chart type (bar, pie, line, or scatter)
# 2. The SQL query to get the data
# 3. Which column is x axis (labels)
# 4. Which column is y axis (values, must be numeric)
# 5. A short chart title

# Rules:
# - Return ONLY a valid JSON object, nothing else
# - No explanations, no markdown, no code blocks
# - SQL must use only tables and columns from the schema
# - y_column must always be a numeric column
# - For pie charts use 2 columns max (label + value)
# - For trends over time use line chart
# - For comparisons use bar chart
# - For proportions use pie chart

# Schema:
# {schema_context}

# Question: {question}

# JSON:"""

#     response = llm.chat.completions.create(
#         model=GROQ_MODEL,
#         messages=[{"role": "user", "content": prompt}],
#         temperature=0
#     )

#     raw = response.choices[0].message.content.strip()

#     raw = raw.replace("```json", "").replace("```", "").strip()

#     try:
#         return json.loads(raw)
#     except json.JSONDecodeError:
#         raise Exception(f"Groq returned invalid JSON: {raw}")


def generate_chart_config(question: str, schema_context: str) -> dict:
    prompt = f"""You are a data visualization expert and PostgreSQL expert.
A user wants a chart. Based on the question and schema below, decide:
1. The best chart type (bar, pie, line, or scatter)
2. The SQL query to get the data
3. Which column is x axis (labels)
4. Which column is y axis (values, must be numeric)
5. A short chart title

Rules:
- Return ONLY a valid JSON object, nothing else
- No explanations, no markdown, no code blocks
- SQL must use only tables and columns from the schema
- y_column must always be a numeric column
- For pie charts use 2 columns max (label + value)
- For trends over time use line chart
- For comparisons use bar chart
- For proportions use pie chart
- Use EXACTLY these JSON keys:
  chart_type, sql, x_column, y_column, title

Example output format:
{{"chart_type": "bar", "sql": "SELECT name, price FROM flowers", "x_column": "name", "y_column": "price", "title": "Flower Prices"}}

Schema:
{schema_context}

Question: {question}

JSON:"""

    response = llm.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    raw = response.choices[0].message.content.strip()
    print(f"Groq raw response:\n{raw}\n")

    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        config = json.loads(raw)
    except json.JSONDecodeError:
        raise Exception(f"Groq returned invalid JSON: {raw}")

    normalized = {
        "chart_type": config.get("chart_type", ""),
        "sql":        config.get("sql")
                      or config.get("sql_query")
                      or config.get("query", ""),
        "x_column":   config.get("x_column")
                      or config.get("x_axis")
                      or config.get("x", ""),
        "y_column":   config.get("y_column")
                      or config.get("y_axis")
                      or config.get("y", ""),
        "title":      config.get("title", "Chart"),
    }

    print(f"normalized config:\n{normalized}\n")

    required = ["chart_type", "sql", "x_column", "y_column"]
    for field in required:
        if not normalized[field]:
            raise Exception(
                f"Missing or empty field: '{field}'\nFull config: {config}"
            )

    return normalized