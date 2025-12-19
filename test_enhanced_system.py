#!/usr/bin/env python3
"""
Enhanced OCR System Test
Test the improved certificate validation system
"""

import asyncio
import os
import sys

# Add parent directory to path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from certificate_field_validator import CertificateFieldValidator
from app.services.enhanced_validation_service import EnhancedValidationService

async def test_enhanced_validation():
    """Test the enhanced validation system"""
    
    print("🚀 Testing Enhanced Certificate Validation System")
    print("=" * 60)
    
    # Initialize services
    validator = CertificateFieldValidator()
    enhanced_validator = EnhancedValidationService()
    
    # Create a test image path (you can replace this with actual certificate path)
    test_image_path = "test_certificate.jpg"  # Replace with actual certificate path
    
    if not os.path.exists(test_image_path):
        print(f"⚠️  Test file {test_image_path} not found.")
        print("Please place a certificate image as 'test_certificate.jpg' in the project root.")
        print("Simulating with mock data...")
        
        # Mock data for demonstration
        from certificate_field_validator import CertificateFields
        mock_fields = CertificateFields()
        mock_fields.roll_number = "1234567"
        mock_fields.date_of_birth = "15/08/2000"
        mock_fields.year_of_passing = "2018"
        mock_fields.course = "12th"
        mock_fields.institution = "Central Board of Secondary Education"
        mock_fields.student_name = "JOHN SMITH"
        mock_fields.marks_percentage = "85.6%"
        
        mock_ocr_text = """
        CENTRAL BOARD OF SECONDARY EDUCATION
        SECONDARY SCHOOL EXAMINATION CERTIFICATE
        
        This is to certify that JOHN SMITH
        Son/Daughter of MR. DAVID SMITH
        Roll Number: 1234567
        Date of Birth: 15/08/2000
        
        has passed the Secondary School Examination
        conducted in March 2018
        
        Marks: 85.6%
        Grade: A1
        """
        
        print("📊 Testing with mock certificate data...")
        
    else:
        print(f"📸 Processing certificate: {test_image_path}")
        
        # Extract fields using enhanced OCR
        print("\n🔍 Step 1: Enhanced Field Extraction")
        mock_fields = validator.extract_fields_from_image(test_image_path)
        
        # Get OCR text
        print("\n🔤 Step 2: OCR Text Extraction")
        import cv2
        import pytesseract
        
        img = cv2.imread(test_image_path)
        if img is not None:
            mock_ocr_text = pytesseract.image_to_string(img, lang='eng', config='--psm 6')
            print(f"   Extracted {len(mock_ocr_text)} characters of text")
        else:
            mock_ocr_text = "Could not read image file"
    
    # Display extracted fields
    print("\n📝 Extracted Fields:")
    print(f"   Roll Number: {mock_fields.roll_number}")
    print(f"   Date of Birth: {mock_fields.date_of_birth}")
    print(f"   Year of Passing: {mock_fields.year_of_passing}")
    print(f"   Course: {mock_fields.course}")
    print(f"   Institution: {mock_fields.institution}")
    print(f"   Student Name: {mock_fields.student_name}")
    print(f"   Marks: {mock_fields.marks_percentage}")
    
    # Run comprehensive validation
    print("\n🎯 Step 3: Comprehensive Validation")
    validation_result = await enhanced_validator.validate_certificate_comprehensive(
        mock_fields, mock_ocr_text
    )
    
    # Display validation results
    print("\n📊 Validation Results:")
    print("=" * 40)
    print(f"   Valid: {validation_result.is_valid}")
    print(f"   Confidence Score: {validation_result.confidence_score:.2f}")
    print(f"   Validation Method: {validation_result.validation_method}")
    
    if validation_result.errors:
        print(f"\n❌ Errors ({len(validation_result.errors)}):")
        for error in validation_result.errors:
            print(f"   - {error}")
    
    if validation_result.warnings:
        print(f"\n⚠️  Warnings ({len(validation_result.warnings)}):")
        for warning in validation_result.warnings:
            print(f"   - {warning}")
    
    print(f"\n📈 Detailed Analysis:")
    for method, details in validation_result.details.get("component_results", {}).items():
        print(f"   {method}: {details}")
    
    # Provide recommendations
    print("\n💡 Recommendations:")
    if validation_result.confidence_score >= 0.8:
        print("   ✅ Certificate appears authentic and well-validated")
    elif validation_result.confidence_score >= 0.6:
        print("   ⚠️  Certificate is likely valid but has some concerns")
    elif validation_result.confidence_score >= 0.4:
        print("   ⚠️  Certificate validity is questionable - manual review recommended")
    else:
        print("   ❌ Certificate appears problematic - verification needed")
    
    return validation_result

async def test_ocr_improvements():
    """Test the OCR improvement features"""
    
    print("\n\n🔬 Testing OCR Improvement Features")
    print("=" * 60)
    
    validator = CertificateFieldValidator()
    
    # Test image preprocessing variants
    print("🔄 Testing multiple preprocessing methods...")
    
    # This would require an actual image file to test
    test_image_path = "test_certificate.jpg"
    
    if os.path.exists(test_image_path):
        import cv2
        
        # Load test image
        img = cv2.imread(test_image_path)
        if img is not None:
            print(f"   Original image shape: {img.shape}")
            
            # Create preprocessing variants
            variants = validator._create_multiple_preprocessing_variants(img)
            print(f"   Created {len(variants)} preprocessing variants")
            
            # Test OCR with multiple methods
            best_text = validator._extract_text_with_multiple_methods(variants)
            print(f"   Best OCR result: {len(best_text)} characters")
            print(f"   Sample text: {best_text[:200]}...")
            
        else:
            print("   Could not load test image")
    else:
        print("   No test image available - skipping OCR improvement test")
        print("   Place a certificate image as 'test_certificate.jpg' to test OCR improvements")

def demonstrate_system_features():
    """Demonstrate the key features of the enhanced system"""
    
    print("\n\n🌟 Enhanced System Features")
    print("=" * 60)
    
    features = [
        "📄 Multi-format PDF processing (PyMuPDF + pdf2image fallbacks)",
        "🔍 Multiple OCR configurations and preprocessing variants",
        "🎯 Smart field extraction using contextual patterns",
        "🏛️  Institution-specific validation (CBSE, ICSE, University)",
        "🧠 Enhanced validation with confidence scoring",
        "⚡ Async processing for better performance",
        "🛡️  Comprehensive error handling and fallbacks",
        "📊 Detailed validation reporting with warnings",
        "🔄 Multiple validation strategies combined",
        "💡 Smart status determination based on confidence"
    ]
    
    for feature in features:
        print(f"   {feature}")
    
    print("\n📋 System Architecture:")
    print("   1. File Upload → S3 Storage")
    print("   2. PDF Conversion (if needed)")
    print("   3. Multi-variant Image Preprocessing")
    print("   4. Enhanced OCR with Multiple Configurations")
    print("   5. Smart Field Extraction (Context + Template + Position)")
    print("   6. Comprehensive Validation (5 validation strategies)")
    print("   7. Confidence-based Status Determination")
    print("   8. Detailed Result Reporting")

if __name__ == "__main__":
    print("🎓 Enhanced Certificate Validation System - Test Suite")
    print("=" * 80)
    
    # Run the tests
    asyncio.run(test_enhanced_validation())
    asyncio.run(test_ocr_improvements())
    demonstrate_system_features()
    
    print("\n" + "=" * 80)
    print("✅ Test suite completed!")
    print("\n💡 To test with your own certificates:")
    print("   1. Place certificate image as 'test_certificate.jpg'")
    print("   2. Or use the web interface at http://localhost:3000")
    print("   3. Upload certificates through the UI for full testing")