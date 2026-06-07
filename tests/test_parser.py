from __future__ import annotations

import io
import zipfile

import pytest

from universal_parser import parse
from universal_parser.record import Record

try:
    import fitz
except ImportError:
    fitz = None

try:
    from docx import Document
except ImportError:
    Document = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None

try:
    from openpyxl import Workbook
except ImportError:
    Workbook = None

try:
    from PIL import Image, ImageDraw, ImageFont
    import pytesseract
except ImportError:
    Image = None
    pytesseract = None


def _make_pdf(text: str = "Hello World") -> bytes:
    if fitz is None:
        return b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    return doc.write()


def _make_docx(paragraphs: list[str]) -> bytes:
    if Document is None:
        raise RuntimeError("python-docx required for tests")
    doc = Document()
    for paragraph in paragraphs:
        doc.add_paragraph(paragraph)
    stream = io.BytesIO()
    doc.save(stream)
    return stream.getvalue()


def _make_pptx(slide_text: str) -> bytes:
    if Presentation is None:
        raise RuntimeError("python-pptx required for tests")
    presentation = Presentation()
    slide_layout = presentation.slide_layouts[5]
    slide = presentation.slides.add_slide(slide_layout)
    textbox = slide.shapes.add_textbox(72, 72, 540, 100)
    textbox.text = slide_text
    stream = io.BytesIO()
    presentation.save(stream)
    return stream.getvalue()


def _make_xlsx(data: list[list[object | None]]) -> bytes:
    if Workbook is None:
        raise RuntimeError("openpyxl required for tests")
    workbook = Workbook()
    sheet = workbook.active
    for row_index, row in enumerate(data, start=1):
        for col_index, value in enumerate(row, start=1):
            sheet.cell(row=row_index, column=col_index, value=value)
    stream = io.BytesIO()
    workbook.save(stream)
    return stream.getvalue()


def _make_image(text: str) -> bytes:
    if Image is None:
        raise RuntimeError("Pillow required for tests")
    img = Image.new("RGB", (200, 80), color="white")
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), text, fill="black")
    stream = io.BytesIO()
    img.save(stream, format="PNG")
    return stream.getvalue()


def test_pdf_renamed_to_csv() -> None:
    pdf_bytes = _make_pdf("Renamed PDF")
    records = parse(pdf_bytes)
    assert any(record.source == "pdf" for record in records)
    assert any(record.kind == "data" for record in records)


def test_xlsx_renamed_to_zip() -> None:
    xlsx_bytes = _make_xlsx([[1, 2], [3, 4]])
    records = parse(xlsx_bytes)
    assert any(record.source == "xlsx" for record in records)
    assert any(record.kind == "data" and record.sheet is not None for record in records)


def test_docx_with_bom() -> None:
    docx_bytes = _make_docx(["Hello BOM", "Second line"])
    bytes_with_bom = b"\xef\xbb\xbf" + docx_bytes
    records = parse(bytes_with_bom)
    assert any(record.source == "docx" for record in records)
    assert any("Hello BOM" in str(record.content) for record in records if record.kind == "data")


def test_encrypted_pdf() -> None:
    encrypted_pdf = b"%PDF-1.7\n1 0 obj<<>>endobj\n/Encrypt <<>>\n%%EOF"
    records = parse(encrypted_pdf)
    assert any(record.kind == "error" for record in records)
    assert any("Encrypted" in (record.reason or "") or "password" in (record.reason or "") for record in records)


def test_csv_quoted_commas() -> None:
    sample = b'name,age\n"Aryan, J.",22\n'
    records = parse(sample)
    assert any(record.source == "csv" and record.kind == "data" for record in records)
    assert any(record.content.get("name") == "Aryan, J." for record in records if record.kind == "data")


def test_csv_multiline_values() -> None:
    sample = b'name,comment\n"Alice","Line1\nLine2"\n'
    records = parse(sample)
    assert any(record.source == "csv" and record.kind == "data" for record in records)
    assert any("Line1" in record.content.get("comment", "") for record in records if record.kind == "data")


def test_xml_conversion() -> None:
    xml_bytes = b"<?xml version=\"1.0\"?><root><child id=\"1\">value</child></root>"
    records = parse(xml_bytes)
    assert any(record.source == "xml" and record.kind == "data" for record in records)
    data = next(record.content for record in records if record.source == "xml" and record.kind == "data")
    assert data["tag"] == "root"


def test_yaml_conversion() -> None:
    yaml_bytes = b"name: Aryan\nage: 22\n"
    records = parse(yaml_bytes)
    assert any(record.source == "yaml" and record.kind == "data" for record in records)
    content = next(record.content for record in records if record.source == "yaml")
    assert content["name"] == "Aryan"


def test_toml_conversion() -> None:
    toml_bytes = b"[person]\nname = \"Aryan\"\nage = 22\n"
    records = parse(toml_bytes)
    assert any(record.source == "toml" and record.kind == "data" for record in records)
    content = next(record.content for record in records if record.source == "toml")
    assert content["person"]["name"] == "Aryan"


def test_pdf_extraction() -> None:
    pdf_bytes = _make_pdf("Page extraction test")
    records = parse(pdf_bytes)
    pages = [record for record in records if record.source == "pdf" and record.kind == "data"]
    assert pages
    assert any("Page extraction test" in record.content for record in pages)


def test_pptx_extraction() -> None:
    if Presentation is None:
        pytest.skip("python-pptx not installed")
    pptx_bytes = _make_pptx("Hello Slide")
    records = parse(pptx_bytes)
    assert any(record.source == "pptx" and record.kind == "data" for record in records)
    assert any("Hello Slide" in str(record.content) for record in records if record.kind == "data")


def test_xlsx_extraction() -> None:
    if Workbook is None:
        pytest.skip("openpyxl not installed")
    xlsx_bytes = _make_xlsx([[1, 2], [3, 4]])
    records = parse(xlsx_bytes)
    assert any(record.source == "xlsx" and record.kind == "data" for record in records)
    assert any(record.content[0][0] == 1 for record in records if record.kind == "data")


def _has_tesseract() -> bool:
    if pytesseract is None:
        return False
    try:
        _ = pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False


def test_ocr_extraction() -> None:
    if Image is None or not _has_tesseract():
        pytest.skip("Pillow or Tesseract OCR not available")
    image_bytes = _make_image("Test OCR")
    records = parse(image_bytes)
    data = [record for record in records if record.source == "image" and record.kind == "data"]
    assert data, "Expected OCR data records"
    assert any("Test" in record.content for record in data)


def test_zip_bomb_detection() -> None:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("bomb.txt", "A" * 2000000)
    records = parse(stream.getvalue())
    assert any(record.source == "zip" and record.kind == "warning" for record in records)


def test_xxe_detection() -> None:
    xml_bytes = b"<?xml version=\"1.0\"?><!DOCTYPE root [<!ENTITY xxe SYSTEM \"file:///etc/passwd\">]><root>&xxe;</root>"
    records = parse(xml_bytes)
    assert any(record.kind == "warning" and record.source == "xml" for record in records)


def test_macro_detection() -> None:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("word/document.xml", "<document/>")
        archive.writestr("vbaProject.bin", b"binary")
    records = parse(stream.getvalue())
    assert any(record.kind == "warning" and record.reason and "macro" in record.reason.lower() for record in records)


def test_path_traversal_detection() -> None:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("../etc/passwd", "root:x:0:0:\n")
    records = parse(stream.getvalue())
    assert any(record.kind == "warning" and "path traversal" in (record.reason or "").lower() for record in records)


def test_pdf_javascript_detection() -> None:
    pdf_bytes = b"%PDF-1.7\n1 0 obj<<>>endobj\n/JavaScript (app.alert(\"Hi\"))\n%%EOF"
    records = parse(pdf_bytes)
    assert any(record.kind == "warning" and record.source == "pdf" for record in records)


def test_corrupted_pdf() -> None:
    broken_pdf = b"%PDF-1.7\nThis is not a valid PDF file.\n"
    records = parse(broken_pdf)
    assert any(record.kind == "error" and record.source == "pdf" for record in records)


def test_corrupted_xlsx() -> None:
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        archive.writestr("xl/workbook.xml", "<workbook><sheet/></workbook>")
        archive.writestr("[Content_Types].xml", "<Types></Types>")
    records = parse(stream.getvalue())
    assert any(record.kind == "error" and record.source == "xlsx" for record in records)
