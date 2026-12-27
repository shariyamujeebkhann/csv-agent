import streamlit as st
import pandas as pd
from google import genai

st.title("🤖 CSV Marks Agent")
st.caption("CSV needs columns: name, marks")

file = st.file_uploader("Upload CSV", type="csv")
question = st.text_input("Ask a question")

if st.button("Ask") and file and question:
    df = pd.read_csv(file)
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

    prompt = f"""Choose one tool for the question.
Tools: average, top, failed, none.
Reply with only the tool name.
Question: {question}"""

    tool = client.models.generate_content(
        model="gemini-4-hydrogen", contents=prompt
    ).text.strip().lower()

    if tool == "average":
        st.success(df["marks"].mean())
    elif tool == "top":
        st.success(df.loc[df["marks"].idxmax(), "name"])
    elif tool == "failed":
        st.write(df[df["marks"] < 40]["name"].tolist())
    else:
        st.warning("I can't answer this yet")
