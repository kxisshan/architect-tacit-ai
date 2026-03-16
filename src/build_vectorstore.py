from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import os

DATA_DIR = "./data"
INDEX_DIR = "./index"
os.makedirs(INDEX_DIR, exist_ok=True)

def build_index():
    loader = DirectoryLoader(DATA_DIR, glob="**/*.txt", loader_cls=TextLoader)
    documents = loader.load()

    text_splitter = CharacterTextSplitter(chunk_size=200, chunk_overlap=20)
    docs = text_splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")

    db = FAISS.from_documents(docs, embeddings)
    db.save_local(INDEX_DIR, "tacit_index")
    print("✅ Vector store created and saved at:", INDEX_DIR)

if __name__ == "__main__":
    build_index()