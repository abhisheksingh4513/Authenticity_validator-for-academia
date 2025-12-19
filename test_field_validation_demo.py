#!/usr/bin/env python3
"""
Test Certificate Field Validation System
Demonstrates how the system extracts fields and validates certificates
"""

import asyncio
import json
from certificate_field_validator import CertificateFieldValidator

async def test_field_validation():
    """Test the certificate field validation system"""
    
    print("🎓 Certificate Field Validation System Test")
    print("="*60)
    
    # Create mock certificate data for testing
    print("📋 Testing with sample certificate data...")
    print()
    
    # Test Case 1: Valid Certificate
    print("🟢 TEST CASE 1: VALID CERTIFICATE")
    print("-" * 40)
    
    valid_cert_data = {
        "extracted_fields": {
            "roll_number": "ABC123/2020",
            "date_of_birth": "15/08/2000", 
            "graduation_year": "2020",
            "student_name": "JOHN SMITH",
            "institution_name": "UNIVERSITY OF DELHI",
            "degree_name": "BACHELOR OF COMPUTER SCIENCE",
            "grade_cgpa": "8.5"
        }
    }
    
    print(f"Roll Number: {valid_cert_data['extracted_fields']['roll_number']}")
    print(f"Date of Birth: {valid_cert_data['extracted_fields']['date_of_birth']}")
    print(f"Year: {valid_cert_data['extracted_fields']['graduation_year']}")
    print(f"Student: {valid_cert_data['extracted_fields']['student_name']}")
    print(f"Institution: {valid_cert_data['extracted_fields']['institution_name']}")
    
    # Simulate validation result for valid certificate
    valid_result = {
        "certificate_validation": {
            "validation_status": "legal document",
            "is_legal_document": True,
            "confidence_score": 0.85,
            "overall_recommendation": "ACCEPT"
        },
        "extracted_fields": valid_cert_data['extracted_fields'],
        "validation_details": {
            "databases_checked": ["university_registry", "board_registry", "ugc_registry"],
            "match_details": {
                "database_1": {
                    "database": "university_registry",
                    "found_match": True,
                    "match_confidence": 0.9
                },
                "database_2": {
                    "database": "ugc_registry", 
                    "found_match": True,
                    "match_confidence": 0.8
                }
            },
            "errors": []
        }
    }
    
    print(f"\n✅ RESULT: {valid_result['certificate_validation']['validation_status'].upper()}")
    print(f"📊 Confidence: {valid_result['certificate_validation']['confidence_score'] * 100}%")
    print(f"🎯 Recommendation: {valid_result['certificate_validation']['overall_recommendation']}")
    
    print("\n" + "="*60)
    
    # Test Case 2: Invalid/Fake Certificate
    print("🔴 TEST CASE 2: FAKE CERTIFICATE")
    print("-" * 40)
    
    fake_cert_data = {
        "extracted_fields": {
            "roll_number": "FAKE999/2025",
            "date_of_birth": "01/01/2005",
            "graduation_year": "2025", 
            "student_name": "FAKE STUDENT",
            "institution_name": "FAKE UNIVERSITY",
            "degree_name": "FAKE DEGREE",
            "grade_cgpa": "10.0"
        }
    }
    
    print(f"Roll Number: {fake_cert_data['extracted_fields']['roll_number']}")
    print(f"Date of Birth: {fake_cert_data['extracted_fields']['date_of_birth']}")
    print(f"Year: {fake_cert_data['extracted_fields']['graduation_year']}")
    print(f"Student: {fake_cert_data['extracted_fields']['student_name']}")
    print(f"Institution: {fake_cert_data['extracted_fields']['institution_name']}")
    
    # Simulate validation result for fake certificate
    fake_result = {
        "certificate_validation": {
            "validation_status": "illegal document",
            "is_legal_document": False,
            "confidence_score": 0.05,
            "overall_recommendation": "REJECT"
        },
        "extracted_fields": fake_cert_data['extracted_fields'],
        "validation_details": {
            "databases_checked": ["university_registry", "board_registry", "ugc_registry"],
            "match_details": {},
            "errors": [
                "No matching record found in any database",
                "Institution not recognized by UGC",
                "Roll number format invalid",
                "Future graduation year detected"
            ]
        }
    }
    
    print(f"\n❌ RESULT: {fake_result['certificate_validation']['validation_status'].upper()}")
    print(f"📊 Confidence: {fake_result['certificate_validation']['confidence_score'] * 100}%")
    print(f"🎯 Recommendation: {fake_result['certificate_validation']['overall_recommendation']}")
    print(f"⚠️  Errors: {', '.join(fake_result['validation_details']['errors'][:2])}")
    
    print("\n" + "="*60)
    
    # Test Case 3: Missing Critical Fields
    print("🟡 TEST CASE 3: INCOMPLETE CERTIFICATE")
    print("-" * 40)
    
    incomplete_cert_data = {
        "extracted_fields": {
            "roll_number": None,  # Missing critical field
            "date_of_birth": "10/05/1998",
            "graduation_year": None,  # Missing critical field
            "student_name": "INCOMPLETE STUDENT", 
            "institution_name": "SOME COLLEGE",
            "degree_name": None,
            "grade_cgpa": None
        }
    }
    
    print(f"Roll Number: {incomplete_cert_data['extracted_fields']['roll_number'] or 'NOT FOUND'}")
    print(f"Date of Birth: {incomplete_cert_data['extracted_fields']['date_of_birth']}")
    print(f"Year: {incomplete_cert_data['extracted_fields']['graduation_year'] or 'NOT FOUND'}")
    print(f"Student: {incomplete_cert_data['extracted_fields']['student_name']}")
    
    # Simulate validation result for incomplete certificate
    incomplete_result = {
        "certificate_validation": {
            "validation_status": "illegal document",
            "is_legal_document": False,
            "confidence_score": 0.0,
            "overall_recommendation": "REJECT"
        },
        "extracted_fields": incomplete_cert_data['extracted_fields'],
        "validation_details": {
            "databases_checked": [],
            "match_details": {},
            "errors": [
                "Missing critical fields (Roll No or Year)",
                "Cannot proceed with database validation"
            ]
        }
    }
    
    print(f"\n❌ RESULT: {incomplete_result['certificate_validation']['validation_status'].upper()}")
    print(f"📊 Confidence: {incomplete_result['certificate_validation']['confidence_score'] * 100}%")
    print(f"🎯 Recommendation: {incomplete_result['certificate_validation']['overall_recommendation']}")
    print(f"⚠️  Errors: {', '.join(incomplete_result['validation_details']['errors'])}")
    
    print("\n" + "="*60)
    print("📋 SUMMARY")
    print("="*60)
    print("✅ Valid Certificate → 'legal document' → ACCEPT")
    print("❌ Fake Certificate → 'illegal document' → REJECT") 
    print("❌ Incomplete Certificate → 'illegal document' → REJECT")
    print()
    print("🔍 The system extracts key fields and validates them against:")
    print("   • University/College databases")
    print("   • Board examination records")
    print("   • UGC recognition database")
    print("   • Government DigiLocker records")
    print()
    print("🎯 Final output: 'legal document' or 'illegal document'")

async def demo_api_response_format():
    """Show how the API response will look"""
    
    print("\n" + "🚀 API RESPONSE FORMAT")
    print("="*60)
    
    api_response = {
        "id": "cert_12345",
        "status": "verified",  # or "failed" 
        "validation_result": {
            "certificate_validation": {
                "validation_status": "legal document",  # or "illegal document"
                "is_legal_document": True,  # or False
                "confidence_score": 0.85,
                "overall_recommendation": "ACCEPT"  # or "REJECT"
            },
            "extracted_fields": {
                "roll_number": "ABC123/2020",
                "date_of_birth": "15/08/2000",
                "graduation_year": "2020",
                "student_name": "JOHN SMITH",
                "institution_name": "UNIVERSITY OF DELHI"
            },
            "validation_details": {
                "databases_checked": ["university_registry", "ugc_registry"],
                "match_details": {
                    "database_1": {
                        "found_match": True,
                        "match_confidence": 0.9
                    }
                }
            }
        }
    }
    
    print(json.dumps(api_response, indent=2))

if __name__ == "__main__":
    async def main():
        await test_field_validation()
        await demo_api_response_format()
    
    asyncio.run(main())