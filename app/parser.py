import os
import logging
from openai import OpenAI
from dotenv import load_dotenv
from app.prompts import get_prompt

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def detect_code_type(plsql_code: str) -> str:
    code_upper = plsql_code.upper()
    if "CREATE OR REPLACE PROCEDURE" in code_upper or "CREATE PROCEDURE" in code_upper:
        return "procedure"
    elif "CREATE OR REPLACE FUNCTION" in code_upper or "CREATE FUNCTION" in code_upper:
        return "function"
    elif "CREATE OR REPLACE TRIGGER" in code_upper or "CREATE TRIGGER" in code_upper:
        return "trigger"
    else:
        return "basic"


def convert_plsql_to_python(plsql_code: str, code_type: str = "auto") -> dict:
    """
    Convert PL/SQL code to Python using GPT-4.

    Args:
        plsql_code: The PL/SQL source code to convert
        code_type: Type of PL/SQL code - auto, basic, procedure, function, trigger

    Returns:
        dict with python_code, code_type, tokens_used, and success status
    """
    try:
        if not plsql_code.strip():
            return {
                "success": False,
                "error": "Input code cannot be empty.",
                "python_code": "",
                "code_type": code_type,
                "tokens_used": 0
            }

        if code_type == "auto":
            code_type = detect_code_type(plsql_code)

        logger.info(f"Converting PL/SQL — detected type: {code_type}")

        system_prompt, user_prompt = get_prompt(plsql_code, code_type)

        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            max_tokens=2000
        )

        python_code = response.choices[0].message.content.strip()
        tokens_used = response.usage.total_tokens

        logger.info(f"Conversion successful — {tokens_used} tokens used")

        return {
            "success": True,
            "python_code": python_code,
            "code_type": code_type,
            "tokens_used": tokens_used,
            "error": None
        }

    except Exception as e:
        logger.error(f"Conversion failed: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "python_code": "",
            "code_type": code_type,
            "tokens_used": 0
        }