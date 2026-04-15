from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.parser import convert_plsql_to_python
from app.validator import validate_python_syntax, calculate_complexity_score

app = FastAPI(
    title="LLM SQL to Python Converter",
    description="Convert legacy PL/SQL code to clean Python using GPT-4",
    version="1.0.0"
)


class ConvertRequest(BaseModel):
    plsql_code: str
    code_type: str = "auto"


class ConvertResponse(BaseModel):
    success: bool
    python_code: str
    code_type: str
    tokens_used: int
    validation: dict
    complexity: dict
    error: str | None = None


@app.get("/")
def root():
    return {"status": "ok", "message": "LLM SQL to Python Converter is running."}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/convert", response_model=ConvertResponse)
def convert(request: ConvertRequest):
    if not request.plsql_code.strip():
        raise HTTPException(status_code=400, detail="PL/SQL code cannot be empty.")

    complexity = calculate_complexity_score(request.plsql_code)
    result = convert_plsql_to_python(request.plsql_code, request.code_type)

    if not result["success"]:
        raise HTTPException(status_code=500, detail=result["error"])

    validation = validate_python_syntax(result["python_code"])

    return ConvertResponse(
        success=result["success"],
        python_code=result["python_code"],
        code_type=result["code_type"],
        tokens_used=result["tokens_used"],
        validation=validation,
        complexity=complexity,
        error=result["error"]
    )