# llm-sql-to-python

Convert legacy **PL/SQL** code to clean, production-ready **Python** using GPT-4.
Built for finance, insurance, and enterprise teams modernising legacy database codebases.

## Features

- Auto-detects PL/SQL type (procedure, function, trigger)
- Tailored prompt templates per code type
- Syntax validation on every output
- Complexity scoring before conversion
- Streamlit UI for visual before/after comparison
- FastAPI REST endpoint for pipeline integration
- Download converted Python files directly
- Full Pytest test suite

## Architecture

```
PL/SQL Input → Type Detection → Prompt Selection → GPT-4 → Python Output
                                                        ↓
                                            Syntax Validation + Complexity Score
```

## Quickstart

```bash
git clone https://github.com/Anne07-Ai/llm-sql-to-python.git
cd llm-sql-to-python

cp .env.example .env
# Add your OpenAI API key to .env

pip install -r requirements.txt

# Run the Streamlit UI
streamlit run ui/streamlit_app.py

# Or run the FastAPI server
uvicorn app.main:app --reload
```

## API endpoint

```bash
curl -X POST http://localhost:8000/convert \
  -H "Content-Type: application/json" \
  -d '{
    "plsql_code": "CREATE OR REPLACE PROCEDURE ...",
    "code_type": "auto"
  }'
```

## Example conversion

**Input PL/SQL:**
```sql
CREATE OR REPLACE PROCEDURE calculate_bonus(
    p_employee_id IN NUMBER,
    p_bonus_amount OUT NUMBER
) AS
    v_salary NUMBER;
BEGIN
    SELECT salary INTO v_salary
    FROM employees
    WHERE employee_id = p_employee_id;

    IF v_salary > 50000 THEN
        p_bonus_amount := v_salary * 0.20;
    ELSE
        p_bonus_amount := v_salary * 0.10;
    END IF;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        p_bonus_amount := 0;
END;
```

**Output Python:**
```python
def calculate_bonus(db: Session, employee_id: int) -> float:
    """
    Calculate employee bonus based on salary.

    Args:
        db: SQLAlchemy database session
        employee_id: The ID of the employee

    Returns:
        Bonus amount as float
    """
    try:
        result = db.execute(
            text("SELECT salary FROM employees WHERE employee_id = :id"),
            {"id": employee_id}
        ).fetchone()

        if result is None:
            return 0.0

        salary = result[0]
        return salary * 0.20 if salary > 50000 else salary * 0.10

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise
```

## Run tests

```bash
pytest tests/
```

## Tech stack

- Python 3.11, FastAPI, Streamlit
- OpenAI GPT-4, Prompt Engineering
- Docker, Pytest