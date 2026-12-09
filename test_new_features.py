#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for new features in Job Radar v9.0
"""

import sys
sys.path.insert(0, '.')

from bot import is_english, detect_visa_sponsorship, location_allowed

def test_language_detection():
    print("=" * 60)
    print("Testing Enhanced Language Detection")
    print("=" * 60)
    
    test_cases = [
        ("Network Engineer position in Berlin", True, "English job title"),
        ("Şebeke Mühendisi İş İlanı", False, "Turkish with special chars"),
        ("Вакансия инженер сети", False, "Russian Cyrillic"),
        ("مطلوب مهندس شبكات", False, "Arabic text"),
        ("Աշխատանք ցանցային ինժեներ", False, "Armenian script"),
        ("Senior Network Administrator required for our team", True, "Full English sentence"),
        ("İş arayanlar için network pozisyonu", False, "Mixed Turkish-English"),
        ("Looking for CCNA certified engineer", True, "English with acronym"),
    ]
    
    passed = 0
    failed = 0
    
    for text, expected, description in test_cases:
        result = is_english(text)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        print(f"{status} | {description}")
        print(f"   Text: {text}")
        print(f"   Expected: {expected}, Got: {result}")
        print()
        
        if result == expected:
            passed += 1
        else:
            failed += 1
    
    print(f"Language Detection: {passed} passed, {failed} failed\n")
    return failed == 0


def test_visa_detection():
    print("=" * 60)
    print("Testing Visa Sponsorship Detection")
    print("=" * 60)
    
    test_cases = [
        ("We offer visa sponsorship for qualified candidates", "yes", "Positive: offer visa"),
        ("Visa sponsorship available for this position", "yes", "Positive: available"),
        ("Must have valid work permit. No visa sponsorship.", "no", "Negative: no sponsorship"),
        ("Candidates must be authorized to work in the EU", "no", "Negative: authorized required"),
        ("Great opportunity with relocation package and visa support", "yes", "Positive: visa support"),
        ("Looking for experienced network engineer", "unknown", "No mention"),
        ("We provide work permit and visa sponsorship", "yes", "Positive: provide work permit"),
        ("Cannot sponsor work visas at this time", "no", "Negative: cannot sponsor"),
    ]
    
    passed = 0
    failed = 0
    
    for text, expected, description in test_cases:
        result = detect_visa_sponsorship(text)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        print(f"{status} | {description}")
        print(f"   Expected: {expected}, Got: {result}")
        print()
        
        if result == expected:
            passed += 1
        else:
            failed += 1
    
    print(f"Visa Detection: {passed} passed, {failed} failed\n")
    return failed == 0


def test_location_filtering():
    print("=" * 60)
    print("Testing Location Filtering (New Countries)")
    print("=" * 60)
    
    test_cases = [
        ("Berlin, Germany", True, "Germany - Berlin"),
        ("Vienna, Austria", True, "Austria - Vienna"),
        ("Warsaw, Poland", True, "Poland - Warsaw"),
        ("Lisbon, Portugal", True, "Portugal - Lisbon"),
        ("Barcelona, Spain", True, "Spain - Barcelona"),
        ("Amsterdam, Netherlands", True, "Netherlands - Amsterdam"),
        ("Baghdad, Iraq", True, "Iraq - Baghdad (existing)"),
        ("Paris, France", False, "France - not in list"),
        ("London, UK", False, "UK - not in list"),
        ("Munich, Germany", True, "Germany - Munich"),
        ("Ankara, Turkey", True, "Turkey - Ankara (existing)"),
    ]
    
    passed = 0
    failed = 0
    
    for location, expected, description in test_cases:
        result = location_allowed(location)
        status = "✅ PASS" if result == expected else "❌ FAIL"
        print(f"{status} | {description}")
        print(f"   Location: {location}, Expected: {expected}, Got: {result}")
        
        if result == expected:
            passed += 1
        else:
            failed += 1
    
    print()
    print(f"Location Filtering: {passed} passed, {failed} failed\n")
    return failed == 0


if __name__ == "__main__":
    print("\n🧪 Job Radar v9.0 - Feature Tests\n")
    
    all_passed = True
    
    all_passed &= test_language_detection()
    all_passed &= test_visa_detection()
    all_passed &= test_location_filtering()
    
    print("=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 60)
    
    sys.exit(0 if all_passed else 1)
