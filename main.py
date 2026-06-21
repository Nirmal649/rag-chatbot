from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash-lite")

# Store uploaded document content
document_store = {}

@app.get("/", response_class=HTMLResponse)
async def root():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "index.html")
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()
    
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    text = content.decode("utf-8", errors="ignore")
    document_store["current"] = text
    return {"message": f"File '{file.filename}' uploaded successfully!",
            "size": len(text)}

@app.post("/chat")
async def chat(question: str = Form(...)):
    if "current" not in document_store:
        return JSONResponse({"answer": "Please upload a document first!"})
    
    context = document_store["current"][:4000]
    
    prompt = f"""You are a helpful RAG assistant. Answer the question based on the document context below.
If the answer is not in the document, say so clearly.

DOCUMENT CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""
    
    try:
        response = model.generate_content(prompt)
        return {"answer": response.text}
    except Exception as e:
        return JSONResponse({"answer": f"Error: {str(e)}"})