import streamlit as st
from helper import ask
from pdf_utils.pdf_utils import load_and_chunk_pdfs, get_relevant_chunks

# Streamlit page setup
st.set_page_config(
    page_title="Revision AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Revision AI Chatbot")
st.write("Ask questions about your course lectures")


# Sidebar settings
with st.sidebar:
    st.title("📚 Modules")

    module = st.radio(
        "Select a module:",
        [
            "All Modules",
            "Artificial Intelligence and Machine Learning",
            "Computer Mathematics and Declarative Programming",
            "User Experience Design"
        ]
    )

    st.divider()

    st.title("🤖 AI Model")

    api_choice = st.radio(
        "Choose your AI:",
        ["Gemini", "Local (Ollama)"],
        captions=[
            "Fast, cloud-based",
            "Private, runs on your computer"
        ]
    )

    local_model = "llama3"

    if api_choice == "Local (Ollama)":
        local_model = st.selectbox(
            "Local model:",
            ["llama3", "phi3"],
            help="Make sure you've run: ollama pull <model>"
        )

        st.info("⚠️ Make sure Ollama is running locally first!")

    reload_clicked = st.button("🔄 Reload PDFs")


# Maps module selection to folder/file-name search terms
module_filter_map = {
    "All Modules": None,
    "Artificial Intelligence and Machine Learning": "artificial intelligence and machine learning",
    "Computer Mathematics and Declarative Programming": "computer mathematics and declarative programming",
    "User Experience Design": "user experience design"
}


# Load PDFs once and store chunks in session state
if "chunks" not in st.session_state or reload_clicked:
    with st.spinner("Loading PDFs and building vector search index..."):
        st.session_state["chunks"] = load_and_chunk_pdfs("pdfs")


# Store chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


chunks = st.session_state["chunks"]

st.write(f"Loaded chunks: {len(chunks)}")


# Display previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# User input
prompt = st.chat_input("Ask something about your lectures")


if prompt:
    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Get selected module filter
    source_filter = module_filter_map[module]

    # Retrieve relevant lecture chunks using vector search
    relevant_chunks, source_files = get_relevant_chunks(
        prompt,
        top_k=5,
        source_filter=source_filter
    )

    # Combine retrieved chunks into context for the AI
    context = "\n\n".join(relevant_chunks)

    # Prompt sent to Gemini or Ollama
    full_prompt = f"""
You are an AI Chatbot helping students revise their university lecture material.

Answer the question using only the lecture content below.

Rules:
- If the answer is clearly in the lecture content, explain it clearly.
- If the answer is only partly covered, explain what is covered and say what is missing.
- If the answer is genuinely not in the lecture content, say:
"This is not covered in the lecture material."
- Do not make up facts outside the lecture content.

Lecture Content:
{context}

Student Question:
{prompt}
"""

    with st.spinner("Revision AI Chatbot is thinking..."):
        response = ask(
            full_prompt,
            api_choice=api_choice,
            local_model=local_model
        )

    # Display assistant response
    with st.chat_message("assistant"):
        st.markdown(response)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    # Debug section: show retrieved chunks
    with st.expander("📄 Retrieved Chunks"):
        for i, chunk in enumerate(relevant_chunks, start=1):
            st.markdown(f"**Chunk {i}**")
            st.write(chunk[:700] + ("..." if len(chunk) > 700 else ""))

    # Show source files
    with st.expander("📁 Source Files"):
        unique_sources = sorted(set(source_files))

        if unique_sources:
            for src in unique_sources:
                st.write(src)
        else:
            st.write("No source files found.")