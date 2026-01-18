from fastapi import FastAPI
from query_v1 import initialize_index, initialize_agent, get_unique_page_numbers
from query_page import initialize_agent_with_page_filter
from indexing import find_existing_file_id
from llama_index.core.memory import Memory
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Header, Depends, status
from llama_cloud.client import LlamaCloud
from typing import Dict
from io import BytesIO


def verify_credentials(
    username: str = Header(..., description="Username for authentication"),
    password: str = Header(..., alias="pass", description="Password for authentication")
):
    if username != "aurainteract" or password != "aurainteract":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Credentials",
        )


app = FastAPI(dependencies=[Depends(verify_credentials)])
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


memory_query_document = Memory.from_defaults(session_id="my_session_1", token_limit=40000)
memory_query_page = Memory.from_defaults(session_id="my_session_2", token_limit=40000)
index = initialize_index()
client = LlamaCloud(token=os.getenv("LLAMA_INDEX_API_KEY"))
agent = initialize_agent(index)



@app.post("/upload_pdf/")
async def upload_pdf(file: UploadFile = File(...)) -> Dict[str, str]:
    """
    Upload the PDF to LlamaCloud (if not already present), submit indexing job,
    and return a structured response based on existence/uploading.
    """
    filename = file.filename

    # 1️⃣ Check if file already exists
    existing_id = find_existing_file_id(filename, client)
    if existing_id:
        return {
            "file_name": filename,
            "file_id": existing_id,
            "status": "already_uploaded",
            "message": (
                f"File '{filename}' already exists with ID {existing_id}. "
                "You can directly ask questions on this document."
            ),
        }

    # 2️⃣ Upload new file
    content = await file.read()
    file_obj = BytesIO(content)
    file_obj.name = file.filename 



    upload_resp = client.files.upload_file(
        organization_id="b5bfaf27-b765-4138-be93-b0ab6b7648ff",
        upload_file=file_obj
    )
    file_id = upload_resp.id

    print(f"Uploaded file '{filename}' with ID {file_id}.")

    return {
        "file_name": filename,
        "file_id": file_id,
        "status": "uploading",
        "message": (
            f"File '{filename}' is being uploaded and processed. "
            "Please wait up to ~10 minutes while we perform OCR and indexing."
        ),
    }



@app.get("/job_status/{job_id}")
def job_status(job_id: str):
    """
    Given a job ID from a previous upload, return the current status.
    """
    job_info = client.jobs.get_jobs_api_v_1_jobs_get(job_id)
    return {"job_id": job_id, "status": job_info.status}



@app.post("/query/document/")
async def query_document(question: str):
    response = await agent.run(question, memory=memory_query_document)
    unique_pages = get_unique_page_numbers(response)
    return {"answer": response.response.blocks[0].text, "page_numbers": unique_pages}


@app.post("/query/page/")
async def query_page(question: str, page_number: int):
    agent = initialize_agent_with_page_filter(index, page_number)
    response = await agent.run(question, memory=memory_query_page)
    return {"answer": response.response.blocks[0].text, "page_numbers": [page_number]}