from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

INDEX_DIR = "./index"
MODEL_NAME = "llama3.2" # Make sure Ollama is running in the background!

# Helper function to format the retrieved documents into a single string
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def load_rag_chain():
    # 1. Load the database and embeddings
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    db = FAISS.load_local(INDEX_DIR, embeddings, "tacit_index", allow_dangerous_deserialization=True)
    retriever = db.as_retriever(search_kwargs={"k": 2})

    # 2. Setup the LLM
    llm = OllamaLLM(model=MODEL_NAME, temperature=0.3)

    # 3. Setup the Prompt
    prompt_template = """Use the context to answer the question clearly and professionally.
If unsure, say: 'I don't know based on the available architectural knowledge.'

Context: {context}

Question: {question}
Answer:"""
    prompt = PromptTemplate.from_template(prompt_template)

    # 4. The modern LCEL Chain (Replaces RetrievalQA)
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain

def query_knowledge(question: str):
    qa_chain = load_rag_chain()
    return qa_chain.invoke(question)

# This lets you test the script directly in your terminal
if __name__ == "__main__":
    while True:
        q = input("\n❓ Ask an architectural question (or 'quit'): ")
        if q.lower() == 'quit':
            break
        print("\n🧠 Answer:", query_knowledge(q))