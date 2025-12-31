# --- HERE IS YOUR ALIASED IMPORT ---
from app.models import user as user_model
from app.schemas import user as user_schema

router = APIRouter(
    prefix="/users",
    tags=["User Management"]
)

# Define where to save the proofs
UPLOAD_DIR = "static/proofs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/request-manager", response_model=user_schema.ManagerRequestResponse)
def request_manager_access(
    # 1. Receive Form Data (Strings)
    organization_name: str = Form(...),
    organization_id: str = Form(...),
    reason: str = Form(None),
    
    # 2. Receive the File
    id_proof: UploadFile = File(...),
    
    # 3. Standard Dependencies
    db: Session = Depends(get_db),
    current_user: user_model.User = Depends(get_current_user)
):
    # --- Check 1: Did they already request? ---
    existing_request = db.query(user_model.ManagerRequest).filter(
        user_model.ManagerRequest.user_id == current_user.id
    ).first()
    
    if existing_request:
        raise HTTPException(status_code=400, detail="You have already submitted a request.")

    # --- Check 2: Is it a PDF? ---
    if id_proof.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    # --- Step 3: Save the File to Disk ---
    # We rename the file to avoid conflicts (e.g., "proof_user123_randomUUID.pdf")
    file_extension = ".pdf"
    unique_filename = f"proof_{current_user.id}_{uuid.uuid4().hex}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(id_proof.file, buffer)
    except Exception:
        raise HTTPException(status_code=500, detail="Could not save the file.")

    # --- Step 4: Save Info to Database ---
    new_request = user_model.ManagerRequest(
        user_id=current_user.id,
        organization_name=organization_name,
        organization_id=organization_id,
        reason=reason,
        id_proof_path=file_path, # Saving the PATH, not the file
        status="pending"
    )

    db.add(new_request)
    db.commit()
    db.refresh(new_request)

    return new_request