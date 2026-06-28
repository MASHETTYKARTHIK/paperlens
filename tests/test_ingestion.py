import pytest
from ingestion.pdf_reader import PDFExtractor
from unittest.mock import patch, MagicMock

@patch('ingestion.pdf_reader.fitz.open')
def test_extract_text_from_pdf(mock_fitz_open, tmp_path):
    """Test text extraction from a mocked PDF."""
    mock_doc = MagicMock()
    mock_page = MagicMock()
    
    # We need to mock the block return structure of PyMuPDF
    # get_text("blocks") returns a list of tuples.
    # We only care about the 4th element (text) and 6th element (block type, 0=text).
    mock_page.get_text.return_value = [(0, 0, 0, 0, "Test PDF Content", 0, 0)]
    
    mock_doc.__len__.return_value = 1
    mock_doc.__getitem__.return_value = mock_page
    mock_fitz_open.return_value = mock_doc
    
    test_file = tmp_path / "test.pdf"
    test_file.touch()
    
    text = PDFExtractor.extract_text(str(test_file))
    
    assert text == "Test PDF Content\n\n"
    mock_fitz_open.assert_called_once_with(str(test_file))
