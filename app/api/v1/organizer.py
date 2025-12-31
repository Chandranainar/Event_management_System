from fastapi import APIRouter, Depends, HTTPException, Form, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import os
import shutil

# FIX 1: Import the actual dependency function, not the sessionmaker
from app.core.database import get_db as get_async_session
from app.models.request import ManagerRequest 
from app.schemas.request import OrganizerRequestOut

router = APIRouter()

UPLOAD_DIR = "static/proofs"

@router.post("/request-organizer", response_model=OrganizerRequestOut)
async def request_to_become_organizer(
    user_id: int,
    organization_name: str = Form(...),
    organization_id: str = Form(...),
    reason: str = Form(None),
    id_proof: UploadFile = File(...),
    # FIX 2: Ensure the type hint matches the dependency
    db: AsyncSession = Depends(get_async_session)
):
    # 1. Handle File Saving Logic
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, f"proof_{user_id}_{id_proof.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(id_proof.file, buffer)

    # 2. Map ALL fields to the Model
    new_request = ManagerRequest(
        user_id=user_id,
        organization_name=organization_name,
        organization_id=organization_id,
        id_proof_path=file_path,
        reason=reason,
        status="pending"
    )

    db.add(new_request)
    await db.commit()
    await db.refresh(new_request)
    return new_request