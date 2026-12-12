# Intelligent RAG | ZyroHR

[Open the deployed ZyroHR app](https://intelligent-rag-zyrohr-guukuhj4s8g7uhmrdn9y9z.streamlit.app/)

## Overview

ZyroHR is a Streamlit chatbot that answers questions about the HR policies
of Zyro Dynamics Pvt. Ltd. It uses retrieval-augmented generation (RAG) to
find relevant passages in 11 bundled policy PDFs before generating an answer.
The policy library covers topics such as leave, remote work, compensation,
benefits, workplace conduct, information security, and business travel.

## Run locally

Use Python 3.13 and run the commands from the repository root. If you need
a copy of the repository, run these commands first.

```bash
git clone https://github.com/Mohammad-Salman-Khan/Intelligent-RAG-ZyroHR.git
cd Intelligent-RAG-ZyroHR
```

1. Create a virtual environment and install the dependencies.

   **Windows PowerShell**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   **macOS or Linux**

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   ```

2. Create a key in the [Groq Console](https://console.groq.com/keys). Save the
   following line in a file named `.env` at the repository root and replace the
   placeholder. You can also set `GROQ_API_KEY` in your environment. Keep your
   key private.

   ```dotenv
   GROQ_API_KEY=your_groq_api_key_here
   ```

3. Start the app and open <http://localhost:8501> in your browser.

   **Windows PowerShell**

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

   **macOS or Linux**

   ```bash
   .venv/bin/python -m streamlit run app.py
   ```

The first question builds the search index and may download the embedding
model. An internet connection is required to download the model and send
requests to Groq.

## Using ZyroHR

Choose a suggested question or type your own, such as "How does Earned Leave
accrue every month?" Expand **View source documents** under an answer to see
the retrieved PDF filenames. Consult the relevant policy for important details.

Use the sidebar to start or switch chats, clear the current chat, or toggle
the dark appearance. Chat history lasts for the current Streamlit session.
Ask follow-up questions with enough detail to stand on their own, since the
app processes each question independently.

## How it works

1. pypdf extracts text from the PDFs in `data/hr_policies/`.
2. LangChain splits the text into chunks of up to 500 characters with up to
   50 characters of overlap.
3. Sentence Transformers uses `all-MiniLM-L6-v2` to embed the chunks. FAISS
   stores the vectors in an in-memory `IndexFlatL2` index.
4. For each in-scope question, FAISS retrieves up to eight chunks. The app
   sends the question and retrieved text to `openai/gpt-oss-120b` through Groq.
5. The prompt asks the model to answer from the supplied policy text and say
   when it lacks enough information. The app displays the answer and the
   names of the retrieved PDFs.

After editing or replacing a policy PDF, restart Streamlit to rebuild the
index on the next question.

## Repository files

| Path | Purpose |
| --- | --- |
| [`app.py`](app.py) | Streamlit chat interface and session state |
| [`rag_pipeline.py`](rag_pipeline.py) | PDF ingestion, indexing, retrieval, and answer generation |
| [`requirements.txt`](requirements.txt) | Python dependencies |
| [`data/hr_policies/`](data/hr_policies/) | The 11 source policy PDFs |
| [`intelligent_rag.ipynb`](intelligent_rag.ipynb) | Pipeline walkthrough and batch evaluation |
| [`test.csv`](test.csv) | 20 evaluation questions with question IDs |
| [`submission.csv`](submission.csv) | Generated answers keyed by question ID |

The evaluation notebook reads `test.csv` and writes `submission.csv` when run
from the repository root with `GROQ_API_KEY` configured.

## Streamlit Community Cloud

For a new deployment, select `app.py` as the entry point. Add the key to the
app's **Secrets** settings as a top-level entry.

```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

[Streamlit Community Cloud secrets documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)
