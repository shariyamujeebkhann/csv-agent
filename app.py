import streamlit as st
import pandas as pd
from google import genai

st.title("🤖 CSV Marks Agent")
st.caption("CSV needs columns: name, marks (attendance is optional)")

st.info("""**I can tell you:**
- 📊 Average and median marks
- ➕ Total (sum) of marks
- ➖ Difference between highest and lowest
- 🏆 Top student and 🔻 lowest student
- ✅ Passed and ❌ failed students (pass = 40)
- 🔢 Number of students
- 🗓️ Average attendance""")

file = st.file_uploader("Upload CSV", type="csv")
question = st.text_input("Ask a question")

if st.button("Ask") and file and question:
    df = pd.read_csv(file)
    m = df["marks"]

    tools = {
        "average": lambda: round(m.mean(), 2),
        "median": lambda: m.median(),
        "sum": lambda: m.sum(),
        "difference": lambda: m.max() - m.min(),
        "top": lambda: df.loc[m.idxmax(), "name"],
        "lowest": lambda: df.loc[m.idxmin(), "name"],
        "passed": lambda: df[m >= 40][["name", "marks"]],
        "failed": lambda: df[m < 40][["name", "marks"]],
        "count": lambda: len(df),
        "attendance": lambda: round(df["attendance"].mean(), 2),
    }

    prompt = f"""Choose one tool for the question.
Tools: {", ".join(tools)}, none.
difference means highest marks minus lowest marks.
If the question needs anything else, choose none.
Reply with only the tool name.
Question: {question}"""

    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    tool = client.models.generate_content(
        model="gemini-4-hydrogen", contents=prompt
    ).text.strip().lower()

    if tool == "attendance" and "attendance" not in df.columns:
        st.warning("Your CSV has no attendance column.")
    elif tool in tools:
        st.caption(f"Tool used: {tool}")
        st.write(tools[tool]())
    else:
        st.warning("I can't answer this yet. Check the list above.")
