#!/usr/bin/env python3
"""
Enhanced Validation Service
Provides intelligent certificate validation with multiple strategies
"""

import re
import asyncio
import aiohttp
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass

@dataclass
class ValidationResult:
    """Enhanced validation result with confidence scoring"""
    is_valid: bool
    confidence_score: float
    validation_method: str
    details: Dict[str, any]
    errors: List[str]
    warnings: List[str]

class EnhancedValidationService:
    """Enhanced validation service with multiple validation strategies"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Known institution patterns for validation
        self.known_institutions = {
            'cbse': {
                'patterns': [r'central.*board.*secondary.*education', r'cbse'],
                'roll_number_format': r'^\d{7,8}$',
                'valid_years': range(1990, datetime.now().year + 1)
            },
            'icse': {
                'patterns': [r'council.*indian.*school.*examinations', r'icse', r'isc'],
                'roll_number_format': r'^[A-Z0-9]{6,10}$',
                'valid_years': range(1990, datetime.now().year + 1)
            },
            'university': {
                'patterns': [r'university', r'college'],
                'roll_number_format': r'^[A-Z0-9]{6,15}$',
                'valid_years': range(1980, datetime.now().year + 1)
            }
        }
        
        # Common course patterns
        self.valid_courses = [
            r'(10th|tenth|class\s*x)',
            r'(12th|twelfth|class\s*xii)',
            r'(bachelor|b\.?tech|b\.?sc|b\.?com|b\.?a)',
            r'(master|m\.?tech|m\.?sc|m\.?com|m\.?a)',
            r'diploma'
        ]

    async def validate_certificate_comprehensive(self, fields: 'CertificateFields', 
                                               ocr_text: str = "") -> ValidationResult:
        """Comprehensive validation using multiple strategies"""
        
        validation_results = []
        
        # Strategy 1: Field format validation
        format_result = await self._validate_field_formats(fields)
        validation_results.append(format_result)
        
        # Strategy 2: Logical consistency validation
        consistency_result = await self._validate_logical_consistency(fields)
        validation_results.append(consistency_result)
        
        # Strategy 3: Institution-specific validation
        institution_result = await self._validate_institution_specific(fields, ocr_text)
        validation_results.append(institution_result)
        
        # Strategy 4: Cross-reference validation (if external APIs available)
        cross_ref_result = await self._validate_cross_reference(fields)
        validation_results.append(cross_ref_result)
        
        # Strategy 5: OCR confidence validation
        ocr_result = await self._validate_ocr_confidence(fields, ocr_text)
        validation_results.append(ocr_result)
        
        # Combine all validation results
        final_result = self._combine_validation_results(validation_results)
        
        return final_result

    async def _validate_field_formats(self, fields: 'CertificateFields') -> ValidationResult:
        """Validate field formats and patterns"""
        
        errors = []
        warnings = []
        score = 0.0
        total_checks = 0
        
        # Validate roll number format
        if fields.roll_number:
            total_checks += 1
            if re.match(r'^[A-Z0-9]{4,15}$', fields.roll_number, re.IGNORECASE):
                score += 1
            else:
                errors.append(f"Invalid roll number format: {fields.roll_number}")
        
        # Validate date of birth format
        if fields.date_of_birth:
            total_checks += 1
            if self._validate_date_format(fields.date_of_birth):
                score += 1
            else:
                errors.append(f"Invalid date format: {fields.date_of_birth}")
        
        # Validate year of passing
        if fields.year_of_passing:
            total_checks += 1
            try:
                year = int(fields.year_of_passing)
                if 1980 <= year <= datetime.now().year:
                    score += 1
                else:
                    errors.append(f"Invalid passing year: {year}")
            except ValueError:
                errors.append(f"Invalid year format: {fields.year_of_passing}")
        
        # Validate student name
        if fields.student_name:
            total_checks += 1
            if re.match(r'^[A-Za-z\s\.]{2,50}$', fields.student_name):
                score += 1
            else:
                warnings.append(f"Unusual name format: {fields.student_name}")
                score += 0.5  # Partial credit for names
        
        confidence = score / total_checks if total_checks > 0 else 0
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            confidence_score=confidence,
            validation_method="field_format",
            details={"checked_fields": total_checks, "passed_checks": score},
            errors=errors,
            warnings=warnings
        )

    async def _validate_logical_consistency(self, fields: 'CertificateFields') -> ValidationResult:
        """Validate logical consistency between fields"""
        
        errors = []
        warnings = []
        score = 1.0  # Start with full score
        
        # Check age consistency (DOB vs passing year)
        if fields.date_of_birth and fields.year_of_passing:
            try:
                dob = self._parse_date(fields.date_of_birth)
                passing_year = int(fields.year_of_passing)
                
                age_at_passing = passing_year - dob.year
                
                # Reasonable age ranges for different education levels
                if fields.course:
                    course_lower = fields.course.lower()
                    if any(level in course_lower for level in ['10th', 'tenth', 'class x']):
                        if not (14 <= age_at_passing <= 20):
                            errors.append(f"Unrealistic age ({age_at_passing}) for 10th standard")
                            score -= 0.3
                    elif any(level in course_lower for level in ['12th', 'twelfth', 'class xii']):
                        if not (16 <= age_at_passing <= 22):
                            errors.append(f"Unrealistic age ({age_at_passing}) for 12th standard")
                            score -= 0.3
                    elif 'bachelor' in course_lower or 'b.' in course_lower:
                        if not (20 <= age_at_passing <= 30):
                            warnings.append(f"Unusual age ({age_at_passing}) for bachelor's degree")
                            score -= 0.1
                
            except Exception as e:
                warnings.append(f"Could not validate age consistency: {e}")
                score -= 0.1
        
        # Check marks percentage validity
        if fields.marks_percentage:
            try:
                marks = float(re.findall(r'\d+\.?\d*', fields.marks_percentage)[0])
                if not (0 <= marks <= 100):
                    errors.append(f"Invalid marks percentage: {marks}")
                    score -= 0.2
                elif marks > 95:
                    warnings.append(f"Exceptionally high marks: {marks}%")
            except (ValueError, IndexError):
                warnings.append(f"Could not parse marks: {fields.marks_percentage}")
                score -= 0.1
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            confidence_score=max(0, score),
            validation_method="logical_consistency",
            details={"consistency_checks": "age_marks_validation"},
            errors=errors,
            warnings=warnings
        )

    async def _validate_institution_specific(self, fields: 'CertificateFields', 
                                           ocr_text: str) -> ValidationResult:
        """Validate against known institution patterns"""
        
        errors = []
        warnings = []
        score = 0.5  # Neutral score
        institution_type = None
        
        ocr_lower = ocr_text.lower()
        
        # Identify institution type
        for inst_type, config in self.known_institutions.items():
            for pattern in config['patterns']:
                if re.search(pattern, ocr_lower):
                    institution_type = inst_type
                    score += 0.3
                    break
            if institution_type:
                break
        
        if institution_type:
            config = self.known_institutions[institution_type]
            
            # Validate roll number format for this institution type
            if fields.roll_number:
                if re.match(config['roll_number_format'], fields.roll_number):
                    score += 0.2
                else:
                    errors.append(f"Roll number doesn't match {institution_type} format")
                    score -= 0.2
            
            # Validate year range
            if fields.year_of_passing:
                try:
                    year = int(fields.year_of_passing)
                    if year in config['valid_years']:
                        score += 0.1
                    else:
                        warnings.append(f"Year {year} outside typical range for {institution_type}")
                        score -= 0.1
                except ValueError:
                    pass
        else:
            warnings.append("Could not identify institution type from OCR text")
            score -= 0.1
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            confidence_score=min(1.0, max(0, score)),
            validation_method="institution_specific",
            details={"identified_institution": institution_type},
            errors=errors,
            warnings=warnings
        )

    async def _validate_cross_reference(self, fields: 'CertificateFields') -> ValidationResult:
        """Validate against external databases (simulated for now)"""
        
        # This would connect to actual educational databases in production
        # For now, we'll simulate the validation
        
        errors = []
        warnings = []
        score = 0.7  # Assume moderate confidence without real validation
        
        # Simulate database lookup delay
        await asyncio.sleep(0.1)
        
        # Simulated validation logic
        if fields.roll_number and len(fields.roll_number) >= 6:
            # Simulate successful lookup
            score += 0.2
        else:
            warnings.append("Could not verify roll number against educational databases")
            score -= 0.1
        
        return ValidationResult(
            is_valid=True,  # No critical errors in simulation
            confidence_score=score,
            validation_method="cross_reference",
            details={"database_status": "simulated", "lookup_attempted": True},
            errors=errors,
            warnings=warnings
        )

    async def _validate_ocr_confidence(self, fields: 'CertificateFields', 
                                     ocr_text: str) -> ValidationResult:
        """Validate based on OCR quality and confidence"""
        
        errors = []
        warnings = []
        score = 0.5
        
        # Analyze OCR text quality
        if len(ocr_text.strip()) < 50:
            warnings.append("Very short OCR text - image quality may be poor")
            score -= 0.2
        
        # Check for common OCR errors
        suspicious_patterns = [
            r'[^a-zA-Z0-9\s\.\,\:\;\-\/\(\)]',  # Unusual characters
            r'\d[a-zA-Z]\d',  # Numbers mixed with letters
            r'[a-zA-Z]\d[a-zA-Z]'  # Letters mixed with numbers
        ]
        
        suspicious_count = 0
        for pattern in suspicious_patterns:
            suspicious_count += len(re.findall(pattern, ocr_text))
        
        if suspicious_count > 5:
            warnings.append(f"High number of OCR artifacts detected ({suspicious_count})")
            score -= 0.1 * min(suspicious_count / 10, 0.3)
        
        # Check field completeness
        extracted_fields = [f for f in [fields.roll_number, fields.date_of_birth, 
                                       fields.year_of_passing, fields.student_name] if f]
        
        if len(extracted_fields) >= 3:
            score += 0.2
        elif len(extracted_fields) <= 1:
            warnings.append("Very few fields extracted from OCR")
            score -= 0.2
        
        return ValidationResult(
            is_valid=True,
            confidence_score=max(0, min(1, score)),
            validation_method="ocr_confidence",
            details={"suspicious_artifacts": suspicious_count, "extracted_fields": len(extracted_fields)},
            errors=errors,
            warnings=warnings
        )

    def _combine_validation_results(self, results: List[ValidationResult]) -> ValidationResult:
        """Combine multiple validation results into a final result"""
        
        # Weight different validation methods
        weights = {
            'field_format': 0.25,
            'logical_consistency': 0.25,
            'institution_specific': 0.20,
            'cross_reference': 0.15,
            'ocr_confidence': 0.15
        }
        
        weighted_score = 0.0
        total_weight = 0.0
        all_errors = []
        all_warnings = []
        all_details = {}
        
        for result in results:
            weight = weights.get(result.validation_method, 0.1)
            weighted_score += result.confidence_score * weight
            total_weight += weight
            
            all_errors.extend(result.errors)
            all_warnings.extend(result.warnings)
            all_details[result.validation_method] = result.details
        
        final_score = weighted_score / total_weight if total_weight > 0 else 0
        
        # Determine final validity
        critical_errors = len([e for e in all_errors if 'invalid' in e.lower() or 'unrealistic' in e.lower()])
        is_valid = critical_errors == 0 and final_score >= 0.6
        
        return ValidationResult(
            is_valid=is_valid,
            confidence_score=final_score,
            validation_method="comprehensive",
            details={
                "component_results": all_details,
                "final_score": final_score,
                "critical_errors": critical_errors
            },
            errors=all_errors,
            warnings=all_warnings
        )

    def _validate_date_format(self, date_str: str) -> bool:
        """Validate date format"""
        
        date_patterns = [
            r'^\d{1,2}[-/\.]\d{1,2}[-/\.]\d{4}$',
            r'^\d{4}[-/\.]\d{1,2}[-/\.]\d{1,2}$',
            r'^\d{1,2}\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{4}$'
        ]
        
        for pattern in date_patterns:
            if re.match(pattern, date_str.lower()):
                return True
        
        return False

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string into datetime object"""
        
        # Try different date formats
        formats = [
            '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y',
            '%m/%d/%Y', '%m-%d-%Y', '%m.%d.%Y',
            '%Y/%m/%d', '%Y-%m-%d', '%Y.%m.%d'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        raise ValueError(f"Could not parse date: {date_str}")