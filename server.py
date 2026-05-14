import io
import csv
import tempfile
import duckdb
import pandas as pd
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()

state = {
    "conn": None,
    "temp_path": None,
    "columns": [],
    "openai_key": "",
}

@app.get("/", response_class=HTMLResponse)
async def root():
    return (Path(__file__).parent / "index.html").read_text()

@app.post("/upload")
async def upload(file: UploadFile = File(...), openai_key: str = Form(...)):
    try:
        content = await file.read()
        name = file.filename or ""

        if name.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content), na_values=["NA", "N/A", "missing"])
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(content), na_values=["NA", "N/A", "missing"])
        else:
            return JSONResponse({"error": "Unsupported format. Upload a CSV or Excel file."}, status_code=400)

        for col in df.select_dtypes(include=["object"]).columns:
            df[col] = df[col].astype(str)
        for col in df.columns:
            if "date" in col.lower():
                df[col] = pd.to_datetime(df[col], errors="coerce")

        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        df.to_csv(tmp.name, index=False, quoting=csv.QUOTE_ALL)
        tmp.close()

        conn = duckdb.connect()
        conn.execute(f"CREATE TABLE uploaded_data AS SELECT * FROM read_csv_auto('{tmp.name}')")

        state["conn"] = conn
        state["temp_path"] = tmp.name
        state["columns"] = df.columns.tolist()
        state["openai_key"] = openai_key

        preview = df.head(10).fillna("").astype(str).values.tolist()
        return {
            "columns": df.columns.tolist(),
            "preview": preview,
            "rows": len(df),
            "message": f"{len(df):,} rows × {len(df.columns)} columns",
        }
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

@app.post("/query")
async def query(payload: dict):
    from agno.agent import Agent
    from agno.models.openai import OpenAIChat
    from agno.tools.duckdb import DuckDbTools
    from agno.tools.pandas import PandasTools

    question = payload.get("question", "").strip()
    openai_key = payload.get("openai_key", "").strip() or state.get("openai_key", "")

    if not question:
        return JSONResponse({"error": "No question provided."}, status_code=400)
    if not state.get("temp_path"):
        return JSONResponse({"error": "No data loaded. Upload a file first."}, status_code=400)
    if not openai_key:
        return JSONResponse({"error": "OpenAI API key is missing."}, status_code=400)

    try:
        duckdb_tools = DuckDbTools()
        duckdb_tools.load_local_csv_to_table(path=state["temp_path"], table="uploaded_data")

        agent = Agent(
            model=OpenAIChat(id="gpt-4o", api_key=openai_key),
            tools=[duckdb_tools, PandasTools()],
            system_message=(
                "You are an expert data analyst. Use the 'uploaded_data' table to answer queries. "
                "Write DuckDB SQL to solve the user's question. Give clear, concise answers with results."
            ),
            markdown=True,
        )

        response = agent.run(question)
        answer = response.content if hasattr(response, "content") else str(response)
        return {"answer": answer}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
