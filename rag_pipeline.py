
from pathlib import Path
import os
import numpy as np
import faiss

from dotenv import load_dotenv
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate


load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")


PDF_FOLDER = Path("data/hr_policies")


def load_documents():

    documents = []
    pdf_files = sorted(PDF_FOLDER.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No HR policy PDFs found.")

    for pdf_path in pdf_files:
        reader = PdfReader(pdf_path)
        full_text = ""

        for page in reader.pages:
            full_text += (page.extract_text() or "") + "\n"

        documents.append({
            "file_path": pdf_path.name,
            "content": full_text
        })

    return documents


def create_chunks(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", " ", ""]
    )

    all_chunks = []

    for doc in documents:
        chunks = text_splitter.split_text(doc["content"])

        for chunk in chunks:
            all_chunks.append({
                "file_path": doc["file_path"],
                "content": chunk
            })

    return all_chunks


def create_embeddings(all_chunks):

    embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    chunk_texts = [
        chunk["content"] for chunk in all_chunks
    ]

    embeddings = embedding_model.encode(
        chunk_texts,
        show_progress_bar=True
    )

    return embedding_model, np.array(embeddings).astype("float32")


def create_vector_database(embeddings):

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embeddings)

    return index


documents = load_documents()

all_chunks = create_chunks(documents)

embedding_model, embeddings = create_embeddings(all_chunks)

faiss_index = create_vector_database(embeddings)


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    api_key=GROQ_API_KEY
)


prompt = ChatPromptTemplate.from_template("""
You are an HR assistant for Zyro Dynamics Pvt. Ltd.

Answer the employee's question using ONLY the provided HR context.

Rules:
1. Never use outside knowledge.
2. Never invent policy conditions or eligibility.
3. Include all relevant conditions and exceptions.
4. If the context does not provide enough information, clearly state that.
5. Do not make assumptions about an employee's grade or eligibility.
6. For out-of-scope questions, refuse politely.

If information is unavailable, say:
"I could not find this information in the available HR policies."

HR Context:
{context}

Employee Question:
{question}

Answer:
""")


OUT_OF_SCOPE_KEYWORDS = [
    "job opening",
    "job openings",
    "esop",
    "revenue",
    "compare",
    "salesforce",
    "zoho"
]


def retrieve_documents(question, k=8):

    query_embedding = embedding_model.encode([question])

    query_vector = np.array(query_embedding).astype("float32")

    distances, indices = faiss_index.search(query_vector, k)

    retrieved_docs = [
        all_chunks[index]
        for index in indices[0]
        if index != -1
    ]

    return retrieved_docs


def ask_bot(question):

    question_lower = question.lower()

    if any(keyword in question_lower for keyword in OUT_OF_SCOPE_KEYWORDS):
        return {
            "answer": "I can only answer questions related to the available HR policies.",
            "sources": []
        }

    retrieved_docs = retrieve_documents(question)

    context = "\n\n".join(
        doc["content"] for doc in retrieved_docs
    )

    formatted_prompt = prompt.invoke({
        "context": context,
        "question": question
    })

    response = llm.invoke(formatted_prompt)

    return {
        "answer": response.content,
        "sources": list(set(
            doc["file_path"] for doc in retrieved_docs
        ))
    }


print("Intelligent RAG pipeline initialized successfully!")
print("Documents loaded:", len(documents))
print("Chunks created:", len(all_chunks))
print("FAISS vectors:", faiss_index.ntotal)
