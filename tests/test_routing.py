from backend.graph.orchestrator import classify


def test_education_route():
    assert classify("How do I apply for a scholarship?") == "education"


def test_otr_route():
    assert classify("How can I recover my forgotten OTR number?") == "education"


def test_transport_route():
    assert classify("How can I renew my driving licence?") == "transport"


def test_civic_route():
    assert classify("How do I complain about garbage collection?") == "civic"


def test_udid_route():
    assert classify("What are the benefits available for UDID card holders?") == "civic"


def test_disability_scholarship_route():
    assert classify("Are there scholarships for students with disabilities?") == "education"


def test_general_route():
    assert classify("Explain object oriented programming") == "general"
