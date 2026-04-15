import streamlit as st
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.parser import convert_plsql_to_python
from app.validator import validate_python_syntax, calculate_complexity_score

st.set_page_config(
    page_title="PL/SQL to Python Converter",
    page_icon="🔄",
    layout="wide"
)

st.title("🔄 PL/SQL to Python Converter")
st.markdown("Convert legacy PL/SQL code to clean, production-ready Python using GPT-4")

st.sidebar.title("Settings")
code_type = st.sidebar.selectbox(
    "Code Type",
    ["auto", "basic", "procedure", "function", "trigger"],
    help="Select the type of PL/SQL code or use auto-detect"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### About")
st.sidebar.markdown("""
This tool uses GPT-4 to convert legacy PL/SQL code to clean Python.

**Supported types:**
- Stored Procedures
- Functions
- Triggers
- Generic PL/SQL blocks
""")

EXAMPLE_PLSQL = """CREATE OR REPLACE PROCEDURE calculate_bonus(
    p_employee_id IN NUMBER,
    p_bonus_amount OUT NUMBER
) AS
    v_salary NUMBER;
    v_performance_score NUMBER;
BEGIN
    SELECT salary, performance_score
    INTO v_salary, v_performance_score
    FROM employees
    WHERE employee_id = p_employee_id;

    IF v_performance_score >= 90 THEN
        p_bonus_amount := v_salary * 0.20;
    ELSIF v_performance_score >= 75 THEN
        p_bonus_amount := v_salary * 0.10;
    ELSE
        p_bonus_amount := v_salary * 0.05;
    END IF;

    DBMS_OUTPUT.PUT_LINE('Bonus calculated: ' || p_bonus_amount);

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        DBMS_OUTPUT.PUT_LINE('Employee not found');
        p_bonus_amount := 0;
END;"""

col1, col2 = st.columns(2)

with col1:
    st.subheader("PL/SQL Input")
    if st.button("Load Example"):
        st.session_state.plsql_input = EXAMPLE_PLSQL

    plsql_code = st.text_area(
        "Paste your PL/SQL code here",
        value=st.session_state.get("plsql_input", ""),
        height=400,
        placeholder="Paste your PL/SQL code here..."
    )

    if plsql_code:
        complexity = calculate_complexity_score(plsql_code)
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Complexity", complexity["level"])
        with col_b:
            st.metric("Score", complexity["score"])

        with st.expander("Complexity breakdown"):
            for item in complexity["breakdown"]:
                st.write(f"• {item}")

with col2:
    st.subheader("Python Output")

    if st.button("🔄 Convert to Python", type="primary", use_container_width=True):
        if not plsql_code.strip():
            st.error("Please enter some PL/SQL code first.")
        else:
            with st.spinner("Converting with GPT-4..."):
                result = convert_plsql_to_python(plsql_code, code_type)

            if result["success"]:
                st.success(f"Converted successfully! ({result['tokens_used']} tokens used)")
                st.session_state.python_output = result["python_code"]
                st.session_state.code_type_detected = result["code_type"]
            else:
                st.error(f"Conversion failed: {result['error']}")

    if "python_output" in st.session_state:
        python_code = st.session_state.python_output

        validation = validate_python_syntax(python_code)
        if validation["is_valid"]:
            st.success("Syntax validation passed")
        else:
            for error in validation["errors"]:
                st.error(f"Error: {error}")

        if validation["warnings"]:
            for warning in validation["warnings"]:
                st.warning(f"Warning: {warning}")

        st.code(python_code, language="python")

        st.download_button(
            label="Download Python file",
            data=python_code,
            file_name="converted_output.py",
            mime="text/plain"
        )

        col_c, col_d = st.columns(2)
        with col_c:
            st.metric("Detected Type", st.session_state.get("code_type_detected", "N/A"))
        with col_d:
            st.metric("Lines Generated", len(python_code.split("\n")))