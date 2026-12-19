import traceback
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from backend.ai_service import test_gemini, process_notes_with_ai

app = FastAPI(title="MockMind API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/test")
def test_connection():
    return {
        "status": "success",
        "message": "MockMind Python Backend Connected!"
    }


@app.get("/test-ai")
def check_ai():
    return {
        "status": "success",
        "reply": test_gemini()
    }


@app.post("/extract-notes")
async def extract_notes(
    files: list[UploadFile] = File(...),
    mode: str = Form("exact")
):
    try:
        files_data = []
        for file in files:
            file_bytes = await file.read()
            files_data.append((file_bytes, file.content_type))

        processed_html = process_notes_with_ai(files_data, mode=mode)
        return {
            "status": "success",
            "mode": mode,
            "content_html": processed_html
        }
    except Exception as e:
        traceback.print_exc()
        return {
            "status": "error",
            "content_html": f"<p style='color:#dc2626;'><strong>Backend Error:</strong> {str(e)}</p>"
        }
