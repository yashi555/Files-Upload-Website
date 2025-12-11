from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import os
import shutil

app = FastAPI()

# Folders
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# -----------------------------
# ADMIN HOME
# -----------------------------
@app.get("/admin", response_class=HTMLResponse)
async def admin_home(request: Request):
    playlists = os.listdir(UPLOAD_DIR)
    playlists_files = {}

    for p in playlists:
        path = os.path.join(UPLOAD_DIR, p)
        files = os.listdir(path)
        playlists_files[p] = files

    return templates.TemplateResponse(
        "admin_home.html",
        {
            "request": request,
            "playlists_files": playlists_files
        }
    )

# -----------------------------
# CREATE PLAYLIST
# -----------------------------
@app.post("/admin/create_playlist")
async def create_playlist(name: str = Form(...)):
    playlist_path = os.path.join(UPLOAD_DIR, name)
    os.makedirs(playlist_path, exist_ok=True)
    return {"message": f"Playlist '{name}' created successfully!"}


# -----------------------------
# UPLOAD FILE UNDER PLAYLIST
# -----------------------------
@app.post("/admin/upload")
async def upload_file(playlist: str = Form(...), file: UploadFile = File(...)):
    playlist_path = os.path.join(UPLOAD_DIR, playlist)
    os.makedirs(playlist_path, exist_ok=True)

    save_path = os.path.join(playlist_path, file.filename)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"message": f"Uploaded {file.filename} to playlist {playlist}"}


# -----------------------------
# DELETE FILE (ADMIN ONLY)
# -----------------------------
@app.post("/admin/delete_file")
async def delete_file(playlist: str = Form(...), filename: str = Form(...)):
    file_path = os.path.join(UPLOAD_DIR, playlist, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        return {"message": f"Deleted: {filename}"}
    return {"error": "File not found"}


# -----------------------------
# PUBLIC: VIEW ALL PLAYLISTS
# -----------------------------
@app.get("/public/playlists", response_class=HTMLResponse)
async def view_playlists(request: Request):
    playlists = os.listdir(UPLOAD_DIR)
    return templates.TemplateResponse("playlists.html", {"request": request, "playlists": playlists})


# -----------------------------
# PUBLIC: VIEW FILES IN A PLAYLIST
# -----------------------------
@app.get("/public/playlist/{playlist_name}", response_class=HTMLResponse)
async def playlist_files(request: Request, playlist_name: str):
    playlist_path = os.path.join(UPLOAD_DIR, playlist_name)
    if not os.path.exists(playlist_path):
        return HTMLResponse("Playlist not found", status_code=404)

    files = os.listdir(playlist_path)
    return templates.TemplateResponse(
        "playlist_files.html",
        {
            "request": request,
            "playlist": playlist_name,
            "files": files
        }
    )


# -----------------------------
# PUBLIC: PREVIEW FILE
# -----------------------------
@app.get("/public/preview/{playlist}/{filename}")
async def preview_file(playlist: str, filename: str):
    file_path = os.path.join(UPLOAD_DIR, playlist, filename)
    return FileResponse(file_path)


# -----------------------------
# PUBLIC: DOWNLOAD FILE
# -----------------------------
@app.get("/public/download/{playlist}/{filename}")
async def download_file(playlist: str, filename: str):
    file_path = os.path.join(UPLOAD_DIR, playlist, filename)
    return FileResponse(file_path, filename=filename, media_type='application/octet-stream')


# -----------------------------
# MAIN HOME (ADMIN NOT PUBLIC)
# -----------------------------
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
