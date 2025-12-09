from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
import os
from PIL import Image

app = FastAPI()

# Folder to save uploaded files
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# -----------------------------
# 1. Simple File Upload
# -----------------------------
@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {"filename": file.filename, "message": "File uploaded successfully!"}

# -----------------------------
# 2. Upload Image & Resize
# -----------------------------
@app.post("/upload-image/")
async def upload_image(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Open and resize image using Pillow
    try:
        img = Image.open(file_path)
        img = img.resize((200, 200))
        resized_path = os.path.join(UPLOAD_DIR, f"resized_{file.filename}")
        img.save(resized_path)
    except Exception as e:
        return {"error": str(e)}

    return {
        "filename": file.filename,
        "resized_file": f"resized_{file.filename}",
        "message": "Image uploaded & resized successfully!",
    }

# -----------------------------
# 3. Upload Multiple Files
# -----------------------------
@app.post("/upload-multiple/")
async def upload_multiple(files: list[UploadFile] = File(...)):
    saved_files = []
    for file in files:
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as f:
            f.write(await file.read())
        saved_files.append(file.filename)

    return {"uploaded_files": saved_files, "message": "Multiple files uploaded!"}

# -----------------------------
# 4. Upload with Metadata
# -----------------------------
@app.post("/upload-with-meta/")
async def upload_with_meta(
    file: UploadFile = File(...),
    description: str = Form(...),
    username: str = Form(...)
):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {
        "filename": file.filename,
        "uploaded_by": username,
        "description": description,
        "message": "File with metadata uploaded successfully!"
    }

# -----------------------------
# 5. List Uploaded Files
# -----------------------------
@app.get("/files/")
async def list_files():
    files = os.listdir(UPLOAD_DIR)
    return {"files": files}

# -----------------------------
# 6. Download File
# -----------------------------
from fastapi.responses import FileResponse

@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        return JSONResponse(status_code=404, content={"error": "File not found"})
    return FileResponse(file_path, media_type="application/octet-stream", filename=filename)
