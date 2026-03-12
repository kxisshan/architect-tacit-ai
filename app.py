import streamlit as st
from src.query_rag import query_knowledge

st.title("🏛️ Architect's Tacit Knowledge Assistant")
st.write("Ask design questions — get insights from curated expertise.")

# 1. Initialize the memory (session state)
if "messages" not in st.session_state:
    st.session_state.messages = []

# 2. Display all previous messages in the chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. Create the chat input at the bottom of the screen
if question := st.chat_input("Enter your architectural question..."):
    
    # Immediately display the user's question in the UI
    with st.chat_message("user"):
        st.markdown(question)
    
    # Save the user's question to memory
    st.session_state.messages.append({"role": "user", "content": question})

    # Display the AI's "thinking" spinner and final answer
    with st.chat_message("assistant"):
        with st.spinner("Searching knowledge base..."):
            answer = query_knowledge(question)
            st.markdown(answer)
            
    # Save the AI's answer to memory
    st.session_state.messages.append({"role": "assistant", "content": answer})