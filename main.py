from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from PIL import Image
import imagehash
import uuid
import io
import numpy as np
from imwatermark import WatermarkEncoder, WatermarkDecoder
import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate("serviceAccount.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])

def to_png(contents):
    img = Image.open(io.BytesIO(contents)).convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return Image.open(buf).copy()

@app.get("/")
def root():
    return {"status": "TrustMark backend running"}

@app.post("/register")
async def register_asset(file: UploadFile = File(...)):
    contents = await file.read()
    image = to_png(contents)
    phash = str(imagehash.phash(image))
    asset_id = str(uuid.uuid4())[:8]
    arr = np.array(image)
    enc = WatermarkEncoder()
    enc.set_watermark("bytes", asset_id.encode().ljust(8, b"\x00")[:8])
    watermarked = Image.fromarray(enc.encode(arr, "dwtDct"))
    asset_data = {"filename": file.filename, "phash": phash, "asset_id": asset_id}
    db.collection("assets").document(asset_id).set(asset_data)
    print(f"Saved to Firestore: {asset_id}")
    buf = io.BytesIO()
    watermarked.save(buf, format="PNG")
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png", headers={"X-Asset-ID": asset_id, "X-pHash": phash, "X-Filename": file.filename, "Access-Control-Expose-Headers": "X-Asset-ID, X-pHash, X-Filename"})

@app.post("/verify")
async def verify_asset(file: UploadFile = File(...)):
    contents = await file.read()
    image = to_png(contents)
    arr = np.array(image)
    dec = WatermarkDecoder("bytes", 64)
    wm = dec.decode(arr, "dwtDct")
    try:
        extracted_id = wm.decode("utf-8").rstrip("\x00")
    except Exception:
        extracted_id = None
    print(f"Extracted: {extracted_id}")
    if extracted_id:
        doc = db.collection("assets").document(extracted_id).get()
        if doc.exists:
            return {"verified": True, "asset": doc.to_dict()}
    return {"verified": False, "extracted_id": extracted_id}

@app.get("/assets")
def get_assets():
    docs = db.collection("assets").stream()
    return [doc.to_dict() for doc in docs]