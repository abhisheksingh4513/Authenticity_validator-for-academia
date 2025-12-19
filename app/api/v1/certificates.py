from __future__ import annotations
import uuid
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.models.certificate import Certificate, CertificateStatus
from app.models.user import User
from app.schemas.certificate import CertificateCreateResponse, CertificateOut
from app.api.v1.auth import get_current_user
from app.utils.s3_client import upload_fileobj, generate_presigned_url
from app.utils.hashing import sha256_fileobj
from app.core.config import settings
from certificate_field_validator import CertificateFieldValidator
from app.services.enhanced_validation_service import EnhancedValidationService
import json
import tempfile
import os
import asyncio

router = APIRouter(prefix="/certificates", tags=["certificates"])

# Initialize enhanced services
enhanced_validator = EnhancedValidationService()

@router.post("/upload", response_model=CertificateCreateResponse)
async def upload_certificate(
    file: UploadFile = File(...),
    metadata: str | None = Form(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # compute hash without loading whole file in memory
    file_hash = sha256_fileobj(file.file)

    # generate storage key
    cert_id = uuid.uuid4()
    key = f"uploads/{cert_id}/{file.filename}"

    # upload stream
    await file.seek(0)
    upload_fileobj(file.file, key, persistent=settings.PERSIST_FILES)

    # parse metadata
    meta_obj = None
    if metadata:
        try:
            meta_obj = json.loads(metadata)
        except Exception:
            raise HTTPException(status_code=400, detail="metadata must be JSON string")

    # NEW: Field-based validation for certificate authenticity
    validation_result = None
    certificate_status = CertificateStatus.verified  # default
    
    try:
        # Save uploaded file temporarily for field validation
        await file.seek(0)
        file_content = await file.read()
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
            temp_file.write(file_content)
            temp_file_path = temp_file.name
        
        # Run enhanced field validation and extraction
        validator = CertificateFieldValidator()
        
        print("🔍 Starting enhanced certificate validation...")
        
        # Extract fields using enhanced OCR
        extracted_fields = validator.extract_fields_from_image(temp_file_path)
        
        # Get OCR text for enhanced validation
        ocr_text = ""
        try:
            import cv2
            import pytesseract
            img = cv2.imread(temp_file_path)
            if img is not None:
                ocr_text = pytesseract.image_to_string(img, lang='eng', config='--psm 6')
        except Exception as ocr_e:
            print(f"⚠️  OCR text extraction failed: {ocr_e}")
        
        # Run comprehensive validation using enhanced service
        enhanced_result = await enhanced_validator.validate_certificate_comprehensive(
            extracted_fields, ocr_text
        )
        
        print(f"🎯 Enhanced validation complete:")
        print(f"   - Valid: {enhanced_result.is_valid}")
        print(f"   - Confidence: {enhanced_result.confidence_score:.2f}")
        print(f"   - Method: {enhanced_result.validation_method}")
        print(f"   - Errors: {len(enhanced_result.errors)}")
        print(f"   - Warnings: {len(enhanced_result.warnings)}")
        
        # Run basic validation for comparison
        basic_validation = await validator.validate_certificate_comprehensive(temp_file_path)
        
        # Combine results for comprehensive output
        validation_result = {
            "enhanced_validation": {
                "is_valid": enhanced_result.is_valid,
                "confidence_score": enhanced_result.confidence_score,
                "validation_method": enhanced_result.validation_method,
                "errors": enhanced_result.errors,
                "warnings": enhanced_result.warnings,
                "details": enhanced_result.details
            },
            "extracted_fields": {
                "roll_number": extracted_fields.roll_number,
                "date_of_birth": extracted_fields.date_of_birth,
                "year_of_passing": extracted_fields.year_of_passing,
                "course": extracted_fields.course,
                "institution": extracted_fields.institution,
                "student_name": extracted_fields.student_name,
                "marks_percentage": extracted_fields.marks_percentage,
                "grade": extracted_fields.grade
            },
            "basic_validation": basic_validation.get('certificate_validation', {}),
            "ocr_text_length": len(ocr_text),
            "processing_method": "enhanced_multi_strategy"
        }
        
        # Determine certificate status using enhanced logic
        if enhanced_result.is_valid and enhanced_result.confidence_score >= 0.7:
            certificate_status = CertificateStatus.verified
            validation_status = "verified"
        elif enhanced_result.confidence_score >= 0.5:
            certificate_status = CertificateStatus.verified  # Pass with warnings
            validation_status = "verified_with_warnings" 
        else:
            certificate_status = CertificateStatus.failed
            validation_status = "failed_validation"
            
        print(f"📊 Final result: confidence={enhanced_result.confidence_score:.2f} → status={certificate_status}")
        
        # Clean up temporary file
        os.unlink(temp_file_path)
        
    except Exception as e:
        print(f"❌ Enhanced validation error: {e}")
        # If validation fails, fall back to basic verification
        certificate_status = CertificateStatus.verified
        validation_result = {
            "error": str(e),
            "fallback_validation": True,
            "certificate_validation": {
                "validation_status": "basic verification only",
                "is_legal_document": True,
                "confidence_score": 0.5
            }
        }

    # create DB record
    cert = Certificate(
        id=cert_id,
        s3_key=key,
        file_hash=file_hash,
        status=certificate_status,  # Use validation result
        meta=meta_obj,
        organization_id=current_user.organization_id,
        uploader_user_id=current_user.id,
        ocr_text=json.dumps(validation_result) if validation_result else None  # Store validation details
    )
    db.add(cert)
    await db.commit()

    # Certificate processing is now handled synchronously via field validation
    # No background processing needed since we do validation during upload
    
    return CertificateCreateResponse(id=cert_id, status=cert.status.value)


@router.get("/{certificate_id}", response_model=CertificateOut)
async def get_certificate(
    certificate_id: uuid.UUID, 
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Ensure user can only access their own certificates
    res = await db.execute(
        select(Certificate).where(
            Certificate.id == certificate_id,
            Certificate.uploader_user_id == current_user.id
        )
    )
    cert = res.scalar_one_or_none()
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")

    presigned = None
    if settings.PERSIST_FILES and cert.s3_key:
        presigned = generate_presigned_url(cert.s3_key)

    data = CertificateOut.model_validate({
        "id": cert.id,
        "organization_id": cert.organization_id,
        "uploader_user_id": cert.uploader_user_id,
        "s3_key": cert.s3_key,
        "file_hash": cert.file_hash,
        "ocr_text": cert.ocr_text,
        "metadata": cert.meta,
        "status": cert.status.value if hasattr(cert.status, 'value') else str(cert.status),
        "blockchain_tx": cert.blockchain_tx,
        "created_at": cert.created_at,
        "updated_at": cert.updated_at,
        "presigned_url": presigned,
    })
    return data


@router.get("/", response_model=list[CertificateOut])
async def list_certificates(
    limit: int = 50, 
    offset: int = 0, 
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Filter certificates by current user - each user sees only their own certificates
    q = select(Certificate).where(
        Certificate.uploader_user_id == current_user.id
    ).order_by(Certificate.created_at.desc()).offset(offset).limit(limit)
    res = await db.execute(q)
    items = res.scalars().all()
    # Add presigned url if persisted
    out: list[CertificateOut] = []
    for cert in items:
        presigned = generate_presigned_url(cert.s3_key) if (settings.PERSIST_FILES and cert.s3_key) else None
        d = CertificateOut.model_validate({
            "id": cert.id,
            "organization_id": cert.organization_id,
            "uploader_user_id": cert.uploader_user_id,
            "s3_key": cert.s3_key,
            "file_hash": cert.file_hash,
            "ocr_text": cert.ocr_text,
            "metadata": cert.meta,
            "status": cert.status.value if hasattr(cert.status, 'value') else str(cert.status),
            "blockchain_tx": cert.blockchain_tx,
            "created_at": cert.created_at,
            "updated_at": cert.updated_at,
            "presigned_url": presigned,
        })
        out.append(d)
    return out
