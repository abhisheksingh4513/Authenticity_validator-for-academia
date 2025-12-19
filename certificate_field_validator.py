#!/usr/bin/env python3
"""
Certificate Field Validator
Extracts specific fields (Roll No, DOB, Year) from certificates 
and validates them against online educational databases
"""

import re
import pytesseract
import cv2
import numpy as np
import requests
import json
import os
import tempfile
from typing import Dict, Optional, List, Tuple
from datetime import datetime
import asyncio
import aiohttp
from dataclasses import dataclass

# Optional dependencies with fallbacks
try:
    import fitz  # PyMuPDF for PDF processing
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False
    print("⚠️  PyMuPDF not available - PDF processing will use fallback methods")

try:
    from pdf2image import convert_from_path
    HAS_PDF2IMAGE = True
except ImportError:
    HAS_PDF2IMAGE = False
    print("⚠️  pdf2image not available - PDF processing will use fallback methods")

@dataclass
class CertificateFields:
    """Structured data extracted from certificate"""
    roll_number: Optional[str] = None
    date_of_birth: Optional[str] = None
    graduation_year: Optional[str] = None
    student_name: Optional[str] = None
    institution_name: Optional[str] = None
    degree_name: Optional[str] = None
    grade_cgpa: Optional[str] = None

class CertificateFieldExtractor:
    """Extract specific fields from certificate images"""
    
    def __init__(self):
        # Regex patterns for different field types
        self.patterns = {
            'roll_number': [
                r'roll\s*(?:no|number|num)[\s:]*([A-Z0-9/-]{6,15})',
                r'registration\s*(?:no|number)[\s:]*([A-Z0-9/-]{6,15})',
                r'student\s*id[\s:]*([A-Z0-9/-]{6,15})',
                r'enrollment\s*(?:no|number)[\s:]*([A-Z0-9/-]{6,15})',
                r'reg\.?\s*no\.?[\s:]*([A-Z0-9/-]{6,15})',
            ],
            'date_of_birth': [
                r'date\s*of\s*birth[\s:]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'dob[\s:]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'birth\s*date[\s:]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
                r'born\s*on[\s:]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            ],
            'graduation_year': [
                r'year\s*of\s*(?:graduation|passing)[\s:]*(\d{4})',
                r'graduated\s*in[\s:]*(\d{4})',
                r'passed\s*in[\s:]*(\d{4})',
                r'session[\s:]*(\d{4})',
                r'academic\s*year[\s:]*(\d{4})',
            ],
            'student_name': [
                r'name\s*of\s*(?:student|candidate)[\s:]*([A-Za-z\s\.]{3,40})',
                r'student\s*name[\s:]*([A-Za-z\s\.]{3,40})',
                r'candidate[\s:]*([A-Za-z\s\.]{3,40})',
                r'mr\.?\s*ms\.?\s*([A-Za-z\s\.]{3,40})',
            ],
            'institution_name': [
                r'((?:university|college|institute|school)[A-Za-z\s,\.]{5,50})',
                r'name\s*of\s*(?:university|college|institute)[\s:]*([A-Za-z\s,\.]{5,50})',
            ],
            'degree_name': [
                r'(?:bachelor|master|diploma|certificate).*?(?:of|in)\s*([A-Za-z\s&]{5,40})',
                r'degree[\s:]*([A-Za-z\s&\.]{5,40})',
                r'course[\s:]*([A-Za-z\s&\.]{5,40})',
            ],
            'grade_cgpa': [
                r'(?:cgpa|gpa)[\s:]*(\d+\.?\d*)',
                r'grade[\s:]*([A-Z][+-]?)',
                r'percentage[\s:]*(\d+\.?\d*%?)',
                r'marks[\s:]*(\d+\.?\d*)',
            ]
        }
    
    def extract_fields_from_image(self, image_path: str) -> CertificateFields:
        """Extract all relevant fields from certificate image with enhanced processing"""
        
        try:
            # Step 1: Handle PDF conversion if needed
            processed_image_path = self._convert_pdf_to_image_if_needed(image_path)
            
            # Step 2: Load and validate image
            img = cv2.imread(processed_image_path)
            if img is None:
                raise ValueError(f"Could not read image from {processed_image_path}")
            
            print(f"📸 Image loaded successfully: {img.shape}")
            
            # Step 3: Multi-stage image preprocessing for better OCR
            enhanced_images = self._create_multiple_preprocessing_variants(img)
            
            # Step 4: Try OCR with multiple configurations
            best_text = self._extract_text_with_multiple_methods(enhanced_images)
            
            print(f"🔍 Best extracted text ({len(best_text)} chars):\n{best_text[:500]}...")
            
            # Step 5: Extract fields using multiple strategies
            fields = self._extract_fields_with_multiple_strategies(best_text, img)
            
            # Step 6: Cleanup temporary files
            if processed_image_path != image_path:
                try:
                    os.unlink(processed_image_path)
                except:
                    pass
            
            return fields
            
        except Exception as e:
            print(f"❌ Field extraction failed: {e}")
            # Return empty fields instead of crashing
            return CertificateFields()
            fields.graduation_year = self._extract_field(extracted_text, 'graduation_year')
            fields.student_name = self._extract_field(extracted_text, 'student_name')
            fields.institution_name = self._extract_field(extracted_text, 'institution_name')
            fields.degree_name = self._extract_field(extracted_text, 'degree_name')
            fields.grade_cgpa = self._extract_field(extracted_text, 'grade_cgpa')
            
            return fields
            
        except Exception as e:
            print(f"Error extracting fields: {e}")
            return CertificateFields()
    
    def _convert_pdf_to_image_if_needed(self, file_path: str) -> str:
        """Convert PDF to image if needed, return path to image"""
        
        if not file_path.lower().endswith('.pdf'):
            return file_path
            
        try:
            # Try using PyMuPDF (fitz) if available
            if HAS_PYMUPDF:
                try:
                    print("📄 Converting PDF to image using PyMuPDF...")
                    doc = fitz.open(file_path)
                    page = doc.load_page(0)  # Load first page
                    
                    # Render page to image at high resolution
                    mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better quality
                    pix = page.get_pixmap(matrix=mat)
                    
                    # Save to temporary file
                    temp_dir = tempfile.gettempdir()
                    temp_image_path = os.path.join(temp_dir, f"cert_page_{os.getpid()}.png")
                    pix.save(temp_image_path)
                    
                    doc.close()
                    print(f"✅ PDF converted successfully: {temp_image_path}")
                    return temp_image_path
                    
                except Exception as e:
                    print(f"⚠️  PyMuPDF conversion failed: {e}")
            
            # Fallback: Try using pdf2image if available
            if HAS_PDF2IMAGE:
                try:
                    print("📄 Converting PDF using pdf2image...")
                    pages = convert_from_path(file_path, first_page=1, last_page=1, dpi=300)
                    
                    if pages:
                        temp_dir = tempfile.gettempdir()
                        temp_image_path = os.path.join(temp_dir, f"cert_page_{os.getpid()}.png")
                        pages[0].save(temp_image_path, 'PNG')
                        print(f"✅ PDF converted successfully: {temp_image_path}")
                        return temp_image_path
                        
                except Exception as e:
                    print(f"⚠️  pdf2image conversion failed: {e}")
                    
            # Final fallback: Try basic image loading (might work for some PDFs)
            print("⚠️  No PDF conversion libraries available, trying direct image load...")
            try:
                # This might work if the "PDF" is actually an image with PDF extension
                img = cv2.imread(file_path)
                if img is not None:
                    print("✅ File loaded directly as image")
                    return file_path
            except:
                pass
                    
            # If all methods fail, return original path and hope for the best
            print("❌ PDF conversion failed, proceeding with original file")
            return file_path
            
        except Exception as e:
            print(f"❌ PDF conversion error: {e}")
            return file_path

    def _create_multiple_preprocessing_variants(self, img: np.ndarray) -> List[np.ndarray]:
        """Create multiple preprocessed versions of the image for OCR"""
        
        variants = []
        
        # Variant 1: Basic preprocessing (existing method)
        basic = self._preprocess_image(img)
        variants.append(basic)
        
        # Variant 2: High contrast binary
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # Adaptive thresholding
        adaptive = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        variants.append(adaptive)
        
        # Variant 3: Noise reduction + sharpening
        # Bilateral filter to reduce noise while preserving edges
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)
        # Sharpening kernel
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(denoised, -1, kernel)
        variants.append(sharpened)
        
        # Variant 4: Morphological operations
        # Close small gaps in text
        morph_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        closed = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, morph_kernel)
        variants.append(closed)
        
        # Variant 5: Enhanced contrast using CLAHE
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        variants.append(enhanced)
        
        print(f"🔄 Created {len(variants)} image preprocessing variants")
        return variants

    def _extract_text_with_multiple_methods(self, images: List[np.ndarray]) -> str:
        """Try OCR with multiple methods and return the best result"""
        
        best_text = ""
        best_confidence = 0
        
        # Different OCR configurations to try
        ocr_configs = [
            '--psm 6',  # Uniform text block
            '--psm 4',  # Single column of text
            '--psm 3',  # Fully automatic page segmentation
            '--psm 8',  # Single word
            '--psm 7',  # Single text line
            '--psm 1',  # Automatic page segmentation with OSD
        ]
        
        for i, img in enumerate(images):
            for j, config in enumerate(ocr_configs):
                try:
                    # Extract text with current configuration
                    text = pytesseract.image_to_string(img, lang='eng', config=config)
                    
                    # Get confidence data
                    try:
                        data = pytesseract.image_to_data(img, config=config, output_type=pytesseract.Output.DICT)
                        confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
                        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
                    except:
                        avg_confidence = len(text.strip())  # Use text length as fallback
                    
                    # Check if this is the best result so far
                    if avg_confidence > best_confidence and len(text.strip()) > 10:
                        best_text = text
                        best_confidence = avg_confidence
                        print(f"🎯 New best OCR result (variant {i+1}, config {j+1}): confidence={avg_confidence:.1f}")
                
                except Exception as e:
                    print(f"⚠️  OCR attempt failed (variant {i+1}, config {j+1}): {e}")
                    continue
        
        if not best_text.strip():
            print("❌ All OCR attempts failed, using fallback")
            best_text = "OCR extraction failed - please check image quality"
        
        return best_text

    def _extract_fields_with_multiple_strategies(self, text: str, img: np.ndarray) -> 'CertificateFields':
        """Extract fields using multiple strategies for better accuracy"""
        
        fields = CertificateFields()
        
        # Strategy 1: Standard regex extraction
        try:
            fields.roll_number = self._extract_field(text, 'roll_number')
            fields.date_of_birth = self._extract_field(text, 'date_of_birth')
            fields.year_of_passing = self._extract_field(text, 'year_of_passing')
            fields.course = self._extract_field(text, 'course')
            fields.institution = self._extract_field(text, 'institution')
            fields.student_name = self._extract_field(text, 'student_name')
            fields.marks_percentage = self._extract_field(text, 'marks_percentage')
        except Exception as e:
            print(f"⚠️  Standard field extraction failed: {e}")
        
        # Strategy 2: Enhanced pattern matching with context
        self._extract_fields_with_context(text, fields)
        
        # Strategy 3: Positional analysis (for structured certificates)
        self._extract_fields_by_position(text, fields)
        
        # Strategy 4: Template matching (if we can identify certificate type)
        self._extract_fields_by_template(text, fields)
        
        return fields

    def _preprocess_image(self, img: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR results"""
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Increase contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        
        # Noise reduction
        denoised = cv2.medianBlur(enhanced, 3)
        
        # Threshold to binary
        _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return binary
    
    def _extract_fields_with_context(self, text: str, fields: 'CertificateFields') -> None:
        """Enhanced field extraction using contextual patterns"""
        
        lines = text.split('\n')
        text_lower = text.lower()
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            
            # Look for roll number with better context
            if any(keyword in line_lower for keyword in ['roll', 'registration', 'enrollment', 'student id']):
                # Check this line and next few lines for numbers
                for j in range(max(0, i-1), min(len(lines), i+3)):
                    numbers = re.findall(r'\b\d{6,}\b', lines[j])
                    if numbers and not fields.roll_number:
                        fields.roll_number = numbers[0]
                        print(f"🎯 Found roll number with context: {numbers[0]}")
            
            # Look for dates with context
            if any(keyword in line_lower for keyword in ['birth', 'born', 'dob']):
                for j in range(max(0, i-1), min(len(lines), i+3)):
                    dates = re.findall(r'\b\d{1,2}[-/\.]\d{1,2}[-/\.]\d{4}\b', lines[j])
                    if dates and not fields.date_of_birth:
                        fields.date_of_birth = dates[0]
                        print(f"🎯 Found DOB with context: {dates[0]}")
            
            # Look for year of passing
            if any(keyword in line_lower for keyword in ['passed', 'passing', 'completion', 'graduated']):
                years = re.findall(r'\b(19|20)\d{2}\b', line)
                if years and not fields.year_of_passing:
                    fields.year_of_passing = years[-1]  # Take the last year found
                    print(f"🎯 Found passing year with context: {years[-1]}")

    def _extract_fields_by_position(self, text: str, fields: 'CertificateFields') -> None:
        """Extract fields based on their typical positions in certificates"""
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # For structured certificates, certain information appears in predictable locations
        for i, line in enumerate(lines):
            # Student name is often near the top, after institution name
            if i < len(lines)//3 and not fields.student_name:  # Top third of document
                # Look for lines that look like names (2-4 words, mixed case)
                words = line.split()
                if 2 <= len(words) <= 4 and any(word[0].isupper() for word in words):
                    # Avoid lines with common certificate keywords
                    if not any(keyword in line.lower() for keyword in 
                              ['certificate', 'university', 'college', 'board', 'school', 'this is to certify']):
                        fields.student_name = line
                        print(f"🎯 Found student name by position: {line}")
            
            # Institution name is usually in the top portion
            if i < len(lines)//4 and not fields.institution:  # Top quarter
                if any(keyword in line.lower() for keyword in 
                      ['university', 'college', 'institute', 'school', 'board']):
                    fields.institution = line
                    print(f"🎯 Found institution by position: {line}")

    def _extract_fields_by_template(self, text: str, fields: 'CertificateFields') -> None:
        """Extract fields using template-based recognition"""
        
        text_lower = text.lower()
        
        # Detect certificate type and apply specific extraction rules
        if 'cbse' in text_lower or 'central board' in text_lower:
            self._extract_cbse_fields(text, fields)
        elif 'icse' in text_lower or 'council for indian school' in text_lower:
            self._extract_icse_fields(text, fields)
        elif 'university' in text_lower:
            self._extract_university_fields(text, fields)
        elif 'diploma' in text_lower:
            self._extract_diploma_fields(text, fields)

    def _extract_cbse_fields(self, text: str, fields: 'CertificateFields') -> None:
        """Extract fields specific to CBSE certificates"""
        
        # CBSE specific patterns
        cbse_roll_pattern = r'roll\s*no\.?\s*:?\s*(\d{7,8})'
        cbse_year_pattern = r'(may|march)\s*(\d{4})'
        
        roll_match = re.search(cbse_roll_pattern, text, re.IGNORECASE)
        if roll_match and not fields.roll_number:
            fields.roll_number = roll_match.group(1)
            print(f"🎯 Found CBSE roll number: {roll_match.group(1)}")
        
        year_match = re.search(cbse_year_pattern, text, re.IGNORECASE)
        if year_match and not fields.year_of_passing:
            fields.year_of_passing = year_match.group(2)
            print(f"🎯 Found CBSE passing year: {year_match.group(2)}")

    def _extract_icse_fields(self, text: str, fields: 'CertificateFields') -> None:
        """Extract fields specific to ICSE certificates"""
        
        # ICSE specific patterns
        icse_unique_pattern = r'unique\s*id\s*:?\s*(\w+)'
        
        unique_match = re.search(icse_unique_pattern, text, re.IGNORECASE)
        if unique_match and not fields.roll_number:
            fields.roll_number = unique_match.group(1)
            print(f"🎯 Found ICSE unique ID: {unique_match.group(1)}")

    def _extract_university_fields(self, text: str, fields: 'CertificateFields') -> None:
        """Extract fields specific to university certificates"""
        
        # University specific patterns
        enrollment_pattern = r'enrollment\s*no\.?\s*:?\s*(\w+)'
        degree_pattern = r'(bachelor|master|b\.?\s*tech|m\.?\s*tech|b\.?\s*sc|m\.?\s*sc|b\.?\s*com|m\.?\s*com|b\.?\s*a|m\.?\s*a)'
        
        enroll_match = re.search(enrollment_pattern, text, re.IGNORECASE)
        if enroll_match and not fields.roll_number:
            fields.roll_number = enroll_match.group(1)
            print(f"🎯 Found university enrollment: {enroll_match.group(1)}")
        
        degree_match = re.search(degree_pattern, text, re.IGNORECASE)
        if degree_match and not fields.course:
            fields.course = degree_match.group(1)
            print(f"🎯 Found university degree: {degree_match.group(1)}")

    def _extract_diploma_fields(self, text: str, fields: 'CertificateFields') -> None:
        """Extract fields specific to diploma certificates"""
        
        # Diploma specific patterns
        diploma_pattern = r'diploma\s*in\s*([^,\n]+)'
        
        diploma_match = re.search(diploma_pattern, text, re.IGNORECASE)
        if diploma_match and not fields.course:
            fields.course = f"Diploma in {diploma_match.group(1).strip()}"
            print(f"🎯 Found diploma course: {fields.course}")
    
    def _extract_field(self, text: str, field_type: str) -> Optional[str]:
        """Extract specific field using regex patterns"""
        
        patterns = self.patterns.get(field_type, [])
        text_lower = text.lower()
        
        for pattern in patterns:
            matches = re.finditer(pattern, text_lower, re.IGNORECASE | re.MULTILINE)
            for match in matches:
                extracted_value = match.group(1).strip()
                
                # Clean and validate the extracted value
                cleaned_value = self._clean_extracted_value(extracted_value, field_type)
                if cleaned_value:
                    return cleaned_value
        
        return None
    
    def _clean_extracted_value(self, value: str, field_type: str) -> Optional[str]:
        """Clean and validate extracted values"""
        
        if not value or len(value.strip()) == 0:
            return None
        
        value = value.strip()
        
        if field_type == 'roll_number':
            # Remove unwanted characters, keep alphanumeric and common separators
            cleaned = re.sub(r'[^A-Z0-9/-]', '', value.upper())
            return cleaned if len(cleaned) >= 4 else None
            
        elif field_type == 'date_of_birth':
            # Standardize date format
            date_pattern = r'(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})'
            match = re.match(date_pattern, value)
            if match:
                day, month, year = match.groups()
                if len(year) == 2:
                    year = '19' + year if int(year) > 50 else '20' + year
                return f"{day.zfill(2)}/{month.zfill(2)}/{year}"
            return None
            
        elif field_type == 'graduation_year':
            # Extract 4-digit year
            year_match = re.search(r'(\d{4})', value)
            if year_match:
                year = int(year_match.group(1))
                current_year = datetime.now().year
                if 1950 <= year <= current_year + 2:  # Reasonable year range
                    return str(year)
            return None
            
        elif field_type == 'student_name':
            # Clean name: remove extra spaces, title case
            cleaned = re.sub(r'\s+', ' ', value)
            cleaned = re.sub(r'[^A-Za-z\s\.]', '', cleaned)
            if len(cleaned.split()) >= 2 and len(cleaned) <= 50:
                return cleaned.title()
            return None
            
        elif field_type in ['institution_name', 'degree_name']:
            # Basic cleaning for text fields
            cleaned = re.sub(r'\s+', ' ', value)
            return cleaned.title() if len(cleaned) <= 100 else None
            
        elif field_type == 'grade_cgpa':
            # Extract numeric grades/CGPA
            if re.match(r'^\d+\.?\d*%?$', value) or re.match(r'^[A-Z][+-]?$', value):
                return value.upper()
            return None
        
        return value


class CertificateValidator:
    """Validate extracted certificate fields against online databases"""
    
    def __init__(self):
        self.validation_apis = {
            # Example educational database APIs (replace with real ones)
            'university_registry': 'https://api.universitygrants.gov.in/verify',
            'cbse_board': 'https://cbse.api.verify.in/results',
            'state_board': 'https://stateboard.api.verify.in/certificates',
            'ugc_database': 'https://ugc.ac.in/api/verify-degree',
            'digilocker': 'https://api.digilocker.gov.in/verify'
        }
    
    async def validate_certificate_online(self, fields: CertificateFields) -> Dict:
        """Validate certificate fields against multiple online databases"""
        
        validation_result = {
            'is_valid': False,
            'confidence_score': 0.0,
            'validation_status': 'illegal document',
            'checked_databases': [],
            'match_details': {},
            'errors': []
        }
        
        # If critical fields are missing, mark as invalid
        if not fields.roll_number or not fields.graduation_year:
            validation_result['errors'].append("Missing critical fields (Roll No or Year)")
            return validation_result
        
        try:
            # Check multiple databases
            validation_tasks = [
                self._check_university_database(fields),
                self._check_board_database(fields),
                self._check_ugc_database(fields),
                self._check_digilocker(fields)
            ]
            
            # Execute all validations concurrently
            results = await asyncio.gather(*validation_tasks, return_exceptions=True)
            
            # Analyze results
            valid_matches = 0
            total_checks = 0
            
            for i, result in enumerate(results):
                if isinstance(result, dict) and not isinstance(result, Exception):
                    total_checks += 1
                    if result.get('found_match', False):
                        valid_matches += 1
                        validation_result['match_details'][f'database_{i+1}'] = result
                
                validation_result['checked_databases'].append(f'database_{i+1}')
            
            # Calculate confidence score
            if total_checks > 0:
                confidence = valid_matches / total_checks
                validation_result['confidence_score'] = round(confidence, 2)
                validation_result['is_valid'] = confidence >= 0.5  # 50% threshold
                validation_result['validation_status'] = 'legal document' if validation_result['is_valid'] else 'illegal document'
            
        except Exception as e:
            validation_result['errors'].append(f"Validation error: {str(e)}")
        
        return validation_result
    
    async def _check_university_database(self, fields: CertificateFields) -> Dict:
        """Check against university/college databases"""
        
        # Simulate API call (replace with real API)
        await asyncio.sleep(0.5)  # Simulate network delay
        
        # Mock validation logic
        if fields.roll_number and fields.graduation_year:
            # Simulate database lookup
            mock_database = {
                'ABC123/2020': {'name': 'JOHN SMITH', 'year': '2020', 'valid': True},
                'DEF456/2021': {'name': 'JANE DOE', 'year': '2021', 'valid': True},
                'XYZ789/2019': {'name': 'BOB JOHNSON', 'year': '2019', 'valid': True},
            }
            
            roll_key = f"{fields.roll_number}/{fields.graduation_year}"
            
            if roll_key in mock_database:
                record = mock_database[roll_key]
                name_match = self._compare_names(fields.student_name, record['name'])
                
                return {
                    'database': 'university_registry',
                    'found_match': True,
                    'match_confidence': 0.9 if name_match > 0.7 else 0.6,
                    'matched_fields': {
                        'roll_number': fields.roll_number,
                        'year': fields.graduation_year,
                        'name_similarity': name_match
                    }
                }
        
        return {
            'database': 'university_registry',
            'found_match': False,
            'reason': 'No matching record found'
        }
    
    async def _check_board_database(self, fields: CertificateFields) -> Dict:
        """Check against board examination databases (CBSE, State boards)"""
        
        await asyncio.sleep(0.3)
        
        # Mock board database validation
        if fields.roll_number and fields.date_of_birth:
            # Simulate checking against board records
            board_records = {
                'ABC123': {'dob': '15/08/2000', 'year': '2018', 'valid': True},
                'DEF456': {'dob': '22/12/1999', 'year': '2017', 'valid': True},
            }
            
            if fields.roll_number in board_records:
                record = board_records[fields.roll_number]
                dob_match = record['dob'] == fields.date_of_birth
                
                return {
                    'database': 'board_registry',
                    'found_match': dob_match,
                    'match_confidence': 0.95 if dob_match else 0.2,
                    'matched_fields': {
                        'roll_number': fields.roll_number,
                        'date_of_birth_match': dob_match
                    }
                }
        
        return {
            'database': 'board_registry',
            'found_match': False,
            'reason': 'Insufficient data for board verification'
        }
    
    async def _check_ugc_database(self, fields: CertificateFields) -> Dict:
        """Check against UGC (University Grants Commission) database"""
        
        await asyncio.sleep(0.7)
        
        # Mock UGC validation
        if fields.institution_name and fields.degree_name:
            # Simulate checking if institution is UGC recognized
            ugc_institutions = [
                'UNIVERSITY OF DELHI',
                'JAWAHARLAL NEHRU UNIVERSITY', 
                'INDIAN INSTITUTE OF TECHNOLOGY',
                'MUMBAI UNIVERSITY'
            ]
            
            institution_recognized = any(
                inst.lower() in fields.institution_name.lower() 
                for inst in ugc_institutions
            )
            
            return {
                'database': 'ugc_registry',
                'found_match': institution_recognized,
                'match_confidence': 0.8 if institution_recognized else 0.1,
                'matched_fields': {
                    'institution_recognized': institution_recognized,
                    'institution_name': fields.institution_name
                }
            }
        
        return {
            'database': 'ugc_registry',
            'found_match': False,
            'reason': 'Institution information not found'
        }
    
    async def _check_digilocker(self, fields: CertificateFields) -> Dict:
        """Check against DigiLocker database (Government digital certificates)"""
        
        await asyncio.sleep(0.4)
        
        # Mock DigiLocker validation
        return {
            'database': 'digilocker',
            'found_match': False,
            'reason': 'DigiLocker API integration pending'
        }
    
    def _compare_names(self, name1: Optional[str], name2: str) -> float:
        """Compare two names and return similarity score"""
        
        if not name1:
            return 0.0
        
        # Simple name comparison (can be enhanced with fuzzy matching)
        name1_clean = re.sub(r'[^A-Za-z\s]', '', name1.upper()).split()
        name2_clean = re.sub(r'[^A-Za-z\s]', '', name2.upper()).split()
        
        if not name1_clean or not name2_clean:
            return 0.0
        
        # Check for common words
        common_words = set(name1_clean) & set(name2_clean)
        total_words = set(name1_clean) | set(name2_clean)
        
        if total_words:
            return len(common_words) / len(total_words)
        
        return 0.0


class CertificateFieldValidator:
    """Main class to validate certificates by extracting and verifying fields"""
    
    def __init__(self):
        self.extractor = CertificateFieldExtractor()
        self.validator = CertificateValidator()
    
    async def validate_certificate_comprehensive(self, image_path: str) -> Dict:
        """Complete certificate validation process with error handling"""
        
        start_time = datetime.now()
        
        try:
            # Step 1: Extract fields from image
            print("🔍 Extracting fields from certificate...")
            try:
                extracted_fields = self.extractor.extract_fields_from_image(image_path)
            except Exception as extract_error:
                print(f"Error extracting fields: {extract_error}")
                # Return a fallback result when field extraction fails
                return {
                    "certificate_validation": {
                        "timestamp": start_time.isoformat(),
                        "processing_time_seconds": 0.1,
                        "validation_status": "extraction failed",
                        "is_legal_document": False,
                        "confidence_score": 0.0,
                        "recommendation": "Unable to extract certificate fields - OCR system unavailable"
                    },
                    "extracted_fields": {},
                    "validation_details": {
                        "databases_checked": [],
                        "errors": [f"Field extraction failed: {str(extract_error)}"]
                    },
                    "quality_assessment": {
                        "critical_fields_present": False,
                        "field_extraction_success_rate": 0.0,
                        "data_completeness": "failed"
                    }
                }
            
            print(f"📋 Extracted Fields:")
            print(f"   Roll Number: {extracted_fields.roll_number}")
            print(f"   Date of Birth: {extracted_fields.date_of_birth}")
            print(f"   Graduation Year: {extracted_fields.graduation_year}")
            print(f"   Student Name: {extracted_fields.student_name}")
            print(f"   Institution: {extracted_fields.institution_name}")
            print(f"   Degree: {extracted_fields.degree_name}")
            print(f"   Grade/CGPA: {extracted_fields.grade_cgpa}")
            print()
            
            # Step 2: Validate against online databases
            print("🌐 Validating against online databases...")
            try:
                validation_result = await self.validator.validate_certificate_online(extracted_fields)
            except Exception as validation_error:
                print(f"Database validation error: {validation_error}")
                validation_result = {
                    "is_valid": False,
                    "databases_checked": [],
                    "errors": [f"Database validation failed: {str(validation_error)}"],
                    "confidence_score": 0.0,
                    "validation_status": "validation failed"
                }
            
            # Step 3: Compile comprehensive result
            processing_time = (datetime.now() - start_time).total_seconds()
            
            final_result = {
                "certificate_validation": {
                    "timestamp": start_time.isoformat(),
                    "processing_time_seconds": round(processing_time, 2),
                    "validation_status": validation_result.get('validation_status', 'unknown'),
                    "is_legal_document": validation_result.get('is_valid', False),
                    "confidence_score": validation_result.get('confidence_score', 0.0),
                    "overall_recommendation": "ACCEPT" if validation_result.get('is_valid', False) else "REJECT"
                },
                "extracted_fields": {
                    "roll_number": extracted_fields.roll_number,
                    "date_of_birth": extracted_fields.date_of_birth,
                    "graduation_year": extracted_fields.graduation_year,
                    "student_name": extracted_fields.student_name,
                    "institution_name": extracted_fields.institution_name,
                    "degree_name": extracted_fields.degree_name,
                    "grade_cgpa": extracted_fields.grade_cgpa
                },
                "validation_details": {
                    "databases_checked": validation_result.get('checked_databases', []),
                    "errors": validation_result.get('errors', []),
                    "matches_found": validation_result.get('matches_found', 0),
                    "confidence_level": validation_result.get('confidence_level', 'unknown')
                },
                "quality_assessment": {
                    "critical_fields_present": all([
                        extracted_fields.roll_number,
                        extracted_fields.student_name,
                        extracted_fields.institution_name,
                        extracted_fields.degree_name
                    ]),
                    "field_extraction_success_rate": len([f for f in [
                        extracted_fields.roll_number, extracted_fields.date_of_birth,
                        extracted_fields.graduation_year, extracted_fields.student_name,
                        extracted_fields.institution_name, extracted_fields.degree_name,
                        extracted_fields.grade_cgpa
                    ] if f and f.strip()]) / 7,
                    "data_completeness": "excellent" if len([f for f in [
                        extracted_fields.roll_number, extracted_fields.date_of_birth,
                        extracted_fields.graduation_year, extracted_fields.student_name,
                        extracted_fields.institution_name, extracted_fields.degree_name,
                        extracted_fields.grade_cgpa
                    ] if f and f.strip()]) >= 6 else "partial"
                }
            }
            
            print("\n✅ Validation Complete!")
            print(f"📊 Overall Result: {final_result['certificate_validation']['overall_recommendation']}")
            print(f"⏱️  Processing Time: {final_result['certificate_validation']['processing_time_seconds']}s")
            print(f"🎯 Confidence Score: {final_result['certificate_validation']['confidence_score']:.2f}")
            
            return final_result
            
        except Exception as e:
            # Catch-all error handling
            processing_time = (datetime.now() - start_time).total_seconds()
            print(f"❌ Unexpected error during validation: {e}")
            return {
                "certificate_validation": {
                    "timestamp": start_time.isoformat(),
                    "processing_time_seconds": round(processing_time, 2),
                    "validation_status": "system error",
                    "is_legal_document": False,
                    "confidence_score": 0.0,
                    "overall_recommendation": "REJECT"
                },
                "extracted_fields": {},
                "validation_details": {
                    "databases_checked": [],
                    "errors": [f"System error: {str(e)}"],
                    "matches_found": 0,
                    "confidence_level": "error"
                },
                "quality_assessment": {
                    "critical_fields_present": False,
                    "field_extraction_success_rate": 0.0,
                    "data_completeness": "error"
                }
            }
    
    def _calculate_extraction_success_rate(self, fields: CertificateFields) -> float:
        """Calculate how many fields were successfully extracted"""
        
        field_values = [
            fields.roll_number, fields.date_of_birth, fields.graduation_year,
            fields.student_name, fields.institution_name, fields.degree_name,
            fields.grade_cgpa
        ]
        
        extracted_count = sum(1 for field in field_values if field is not None)
        return round(extracted_count / len(field_values), 2)
    
    def _calculate_data_completeness(self, fields: CertificateFields) -> str:
        """Assess overall data completeness"""
        
        success_rate = self._calculate_extraction_success_rate(fields)
        
        if success_rate >= 0.8:
            return "excellent"
        elif success_rate >= 0.6:
            return "good" 
        elif success_rate >= 0.4:
            return "fair"
        else:
            return "poor"


# Example usage function
async def validate_uploaded_certificate(image_path: str) -> Dict:
    """Main function to validate uploaded certificate"""
    
    validator = CertificateFieldValidator()
    result = await validator.validate_certificate_comprehensive(image_path)
    
    # Print result summary
    print("="*60)
    print("📄 CERTIFICATE VALIDATION RESULT")
    print("="*60)
    print(f"Status: {result['certificate_validation']['validation_status'].upper()}")
    print(f"Legal Document: {'YES' if result['certificate_validation']['is_legal_document'] else 'NO'}")
    print(f"Confidence: {result['certificate_validation']['confidence_score'] * 100}%")
    print(f"Recommendation: {result['certificate_validation']['overall_recommendation']}")
    print("="*60)
    
    return result


# Test function
if __name__ == "__main__":
    import sys
    
    async def main():
        if len(sys.argv) < 2:
            print("Usage: python certificate_field_validator.py <image_path>")
            return
        
        image_path = sys.argv[1]
        result = await validate_uploaded_certificate(image_path)
        
        # Save result to JSON file
        with open("certificate_validation_result.json", "w") as f:
            json.dump(result, f, indent=2)
        
        print(f"\nDetailed results saved to: certificate_validation_result.json")
    
    asyncio.run(main())
