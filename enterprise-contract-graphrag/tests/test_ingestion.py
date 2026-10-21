from src.ingestion.chunker import chunk_contract, document_id
from src.ingestion.cleaner import clean_contract_text
from src.ingestion.section_parser import detect_heading, parse_sections


def test_cleaner_is_deterministic() -> None:
    noisy = "  Acme\u00a0  Corp.\r\n\r\n\r\nSection 1  "
    expected = "Acme Corp.\n\nSection 1"
    assert clean_contract_text(noisy) == expected
    assert clean_contract_text(clean_contract_text(noisy)) == expected


def test_heading_detection_and_sections() -> None:
    assert detect_heading("SECTION 12. Termination") == ("Section", "12", "Termination")
    sections = parse_sections("PREAMBLE\nText.\nSECTION 1. Duties\nAcme shall pay.")
    assert len(sections) >= 2


def test_ids_and_chunks_are_stable_and_linked() -> None:
    text = "SECTION 1. DUTIES\n" + "Acme shall pay invoices. Beta shall provide software. " * 100
    first = chunk_contract(text, target_tokens=140, overlap_tokens=25)
    second = chunk_contract(text, target_tokens=140, overlap_tokens=25)
    assert document_id(text) == document_id(text)
    assert first == second
    assert first[0].previous_chunk_id is None
    assert first[-1].next_chunk_id is None
    assert first[0].next_chunk_id == first[1].chunk_id
    assert all(chunk.text and chunk.chunk_hash for chunk in first)
