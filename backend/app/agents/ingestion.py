from pypdf import PdfReader

def read_document(path):
   try:
       from docling.document_converter import DocumentConverter
       result = DocumentConverter().convert(path)
       return result.document.export_to_markdown()
   except Exception:
       reader = PdfReader(path)
       return "\n\n".join(page.extract_text() or "" for page in reader.pages)

