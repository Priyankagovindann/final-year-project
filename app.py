import streamlit as st
import ollama

def load_knowledge_base(file_path="knowledge_base.txt"):
    """Loads the knowledge base from a text file."""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        st.error("Knowledge base file not found! Please run prepare_data.py first.")
        return None

def generate_response(prompt, context):
    """Generates a response using Ollama, incorporating the scraped data as context."""
    # This is a basic prompt template. For better results, consider using LangChain or LlamaIndex
    # to perform Retrieval-Augmented Generation (RAG).
    full_prompt = f"Using the following information about the college, answer the user's question:\n\n---\n\nCollege Information: {context}\n\n---\n\nUser Question: {prompt}\n\nAnswer:"
    try:
        response = ollama.chat(
            model='deepseek-r1:1.5b',  # Replace with your desired Ollama model
            messages=[{'role': 'user', 'content': full_prompt}],
        )
        return response['message']['content']
    except Exception as e:
        st.error(f"Error communicating with Ollama: {e}. Is Ollama running?")
        return "I'm sorry, I am unable to generate a response at this time."



# --------------------------------------------------------------------------------------------------------------------------
# Streamlit App
st.title("SRIT Chatbot")
st.write("I can answer your questions about our college using information from our website.")

# Load the knowledge base once
knowledge_base_data = load_knowledge_base()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Ask me anything about the college..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate and display assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            if knowledge_base_data:
                response = generate_response(prompt, knowledge_base_data)
                st.markdown(response)
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": response})
            else:
                st.warning("Cannot answer. The knowledge base is not loaded.")
