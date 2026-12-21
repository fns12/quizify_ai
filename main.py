import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
import logging
import math
import os
from dotenv import load_dotenv
import tempfile

st.title("📘 QuizifyAI")
st.subheader("Generate MCQs, QnA, Flashcards, or a Summary from your PDF")

MODEL_NAME = "openai/gpt-oss-120b"
# Groq's free plan allows few requests and tokens per minute, so use a small
# number of large chunks. Longer PDFs are sampled evenly from start to end.
CHUNK_SIZE = 8000
MAX_CHUNKS = 6

# ===============================
# Helper Functions
# ===============================
def load_file(uploaded_file):
    if uploaded_file is not None:
        # Save uploaded file to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_path = tmp_file.name
        
        # Pass temp path to PyPDFLoader
        try:
            return PyPDFLoader(tmp_path).load()
        finally:
            os.remove(tmp_path)
    else:
        return None


def get_chunks(docs):
    # Join the pages first so that short pages share a chunk
    text = "\n\n".join(doc.page_content for doc in docs if doc.page_content.strip())
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=200
    )
    return splitter.split_text(text)

def sample_chunks(chunks):
    if len(chunks) <= MAX_CHUNKS:
        return chunks
    step = (len(chunks) - 1) / (MAX_CHUNKS - 1)
    return [chunks[round(i * step)] for i in range(MAX_CHUNKS)]

def get_llm():
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.error("❌ GROQ_API_KEY not found. Please set it in your .env file.")
        st.stop()
    
    return ChatGroq(
        temperature=0.1,
        groq_api_key=api_key,
        model_name=MODEL_NAME,
        reasoning_effort="low",
        max_retries=4
    )

def generate_prompt(llm, mode, num_questions, difficulty, chunk_text):
    if mode == "QNA":
        prompt = f"""
        You are a knowledgeable teacher. Generate {num_questions} question-answer pairs from the text below.
        Requirements:
        - Questions should be {difficulty} level
        - Answers should be complete, concise, and accurate
        - Include only factual information from the text
        - The format should be:
         Each flashcard MUST follow this exact format:
                Q: <question>
                A: <answer>

                Q: <question>
                A: <answer>
        - Each question must start with "Q:" and each answer with "A:"
        - Each Q/A pair must be separated by a blank line
        Text:
        {chunk_text}
        """
    elif mode == "MCQS":
        prompt = f"""
        You are an educational content creator. Create {num_questions} multiple-choice questions.
        Requirements:
        - Questions should be {difficulty} level
        - Each question must have 4 options (A–D)
        - Clearly indicate the correct option
        - Do not number questions beyond sequential order (1, 2, 3...)
        Text:
        {chunk_text}
        """
    elif mode == "Flashcards":
        prompt = f"""
        You are an expert educator. Create {num_questions} flashcards from the text below.
        Requirements:
            - Difficulty: {difficulty} level
            - Each flashcard MUST follow this exact format:
                Q.1: <question>
                A: <one-line concise answer>

                Q.2: <question>
                A: <one-line concise answer>

                (continue sequentially as Q.3, Q.4, etc.)
            - Absolutely do NOT use "1.Q" or any other numbering style.
            - Answers must be strictly one line (no long explanations).
            - Do not skip numbers.
        Text:
        {chunk_text}
        """
    elif mode == "Summary":
        prompt = f"""
        You are an expert summarizer. Create a clear, concise summary.
        Text:
        {chunk_text}
        """
    else:
        raise ValueError("Invalid mode.")
    return llm.invoke(prompt)

def consolidated_result(llm, mode, num_questions, difficulty, chunks):
    # Share the questions between chunks, with one spare each for duplicates
    per_chunk = num_questions
    if num_questions and len(chunks) > 1:
        per_chunk = math.ceil(num_questions / len(chunks)) + 1

    output = []
    for chunk in chunks:
        result = generate_prompt(llm, mode, per_chunk, difficulty, chunk)
        output.append(result)

    if len(output) == 1:
        return output[0].content

    joined_outputs = "\n\n".join(o.content for o in output)

    prompt = f"Here are {mode} generated from different chunks:\n\n{joined_outputs}\n\n"

    if mode in ["MCQS", "QNA", "Flashcards"]:
        prompt += f"- Ensure {difficulty} level\n"
        prompt += f"- Limit to {num_questions} items\n"
        prompt += "- Remove duplicates\n"
        #- Number sequentially\n
    elif mode == "Summary":
        prompt += "- Merge into a coherent concise summary\n"
    prompt += "Return only the final polished output."

    return llm.invoke(prompt).content

def to_markdown(text):
    # Keep the model's line breaks, and stop "$" from being read as a formula
    return "\n".join(line.rstrip() + "  " for line in text.replace("$", "\\$").splitlines())

# ===============================
# Streamlit App
# ===============================
uploaded_file = st.file_uploader("📂 Upload a PDF file", type=["pdf"])

if uploaded_file:
    docs = load_file(uploaded_file)
    chunks = get_chunks(docs)
    if not chunks:
        st.error("No text found in this PDF. It may be a scanned document.")
        st.stop()
    if len(chunks) > MAX_CHUNKS:
        st.info("This is a long PDF, so questions and summaries use sections sampled across it, not every page.")
        chunks = sample_chunks(chunks)
    llm = get_llm()

    mode = st.radio("Choose a mode:", ["QNA", "MCQS", "Flashcards", "Summary"])

    num_questions, difficulty = None, None
    if mode in ["QNA", "MCQS", "Flashcards"]:
        difficulty = st.selectbox("Select difficulty level:", ["Easy", "Medium", "Hard"])
        num_questions = st.number_input("Enter number of questions:", min_value=1, step=1, max_value=30)

    if st.button("🚀 Generate"):
        with st.spinner("Generating..."):
            try:
                result = consolidated_result(llm, mode, num_questions, difficulty, chunks)
            except Exception:
                logging.exception("Groq request failed")
                st.error("The language model request failed. Please wait a minute and try again.")
                st.stop()
        st.success("✅ Done!")
        with st.container(border=True):
            st.markdown(to_markdown(result))
        with st.expander("Copy as plain text"):
            st.code(result, language=None, wrap_lines=True)
