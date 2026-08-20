import pymupdf


def extract_text(file_path: str) -> str:
    text = ""

    document = pymupdf.open(file_path)

    try:
        for page in document:
            text += page.get_text()
    finally:
        document.close()

    return text