"""Local SlantSolver companion API."""
import os
import time
from io import BytesIO
from typing import Literal
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

VERSION="0.1.0"
MAX_IMAGE_BYTES=8*1024*1024
app=FastAPI(title="SlantSolver Local Companion",version=VERSION)
origins=[x.strip() for x in os.getenv("SLANTSOLVER_ALLOWED_ORIGINS","https://kdbroskii-droid.github.io,http://127.0.0.1:5500,http://localhost:5500").split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=False,allow_methods=["GET","POST"],allow_headers=["Content-Type"])
class AnalyseRequest(BaseModel):
    subject:Literal["maths","reader","science"]
    question:str=Field(min_length=1,max_length=8000)
    passage:str=Field(default="",max_length=30000)
    speed:Literal["instant","fast","normal","slow"]="normal"
def has_ocr():
    try:
        import pytesseract
        from PIL import Image
        return True
    except ImportError:
        return False
@app.get("/api/status")
def status():
    return {"status":"online","version":VERSION,"capabilities":{"ocr":has_ocr()}}
@app.post("/api/ocr")
async def ocr(image:UploadFile=File(...)):
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(415,"Upload an image file.")
    raw=await image.read(MAX_IMAGE_BYTES+1)
    if len(raw)>MAX_IMAGE_BYTES:
        raise HTTPException(413,"Image must be 8 MB or smaller.")
    if not has_ocr():
        raise HTTPException(503,"OCR dependencies are not installed. See README.")
    try:
        from PIL import Image
        import pytesseract
        picture=Image.open(BytesIO(raw)).convert("RGB")
        return {"text":pytesseract.image_to_string(picture,config="--psm 6").strip(),"engine":"tesseract"}
    except Exception as exc:
        raise HTTPException(422,"Could not read this image: "+str(exc)) from exc
@app.post("/api/analyse")
def analyse(p:AnalyseRequest):
    started=time.perf_counter()
    if p.subject=="reader" and not p.passage.strip():
        raise HTTPException(422,"Add the current passage so Reader can check its evidence.")
    if p.subject=="reader":
        answer="Passage and question received"
        steps=["The current passage has been supplied for this session.","The reasoning provider is not configured yet.","Find a sentence that supports a possible answer and compare all options against it."]
    else:
        answer="Question received — reasoning engine not configured"
        steps=["Subject selected: "+p.subject.title()+".","The local companion received your question.","A subject-specific reasoning provider will be added in a later development stage."]
    return {"answer":answer,"steps":steps,"confidence":"Low","note":"This foundation build does not invent answers. Configure a reasoning provider before relying on automated analysis.","processing_ms":round((time.perf_counter()-started)*1000)}
