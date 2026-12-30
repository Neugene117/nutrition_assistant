from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.core.config import MAX_UPLOAD_MB
from app.core.security import current_user
from .vision import recognise

router = APIRouter(prefix="/images", tags=["Image recognition"], dependencies=[Depends(current_user)])


@router.post("/recognise")
def recognise_image(file: UploadFile = File(...), hint: str = Form("", max_length=120)):
    data = file.file.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
    if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"The image is larger than {MAX_UPLOAD_MB} MB")
    try:
        return recognise(data, hint)
    except ValueError as e:
        raise HTTPException(422, str(e))
