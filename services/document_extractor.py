
import fitz
from pathlib import Path
from bs4 import BeautifulSoup


def extract_text(file_path):

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    # Extract PDF text
    if extension == ".pdf":

        text = ""

        with fitz.open(file_path) as document:

            for page_number, page in enumerate(document, start=1):

                page_text = page.get_text("text")

                text += f"\n[Page {page_number}]\n"
                text += page_text

        return text

    # Extract TXT and Markdown
    elif extension in [".txt", ".md"]:

        return file_path.read_text(encoding="utf-8")

    # Extract HTML
    elif extension in [".html", ".htm"]:

        html = file_path.read_text(encoding="utf-8")

        soup = BeautifulSoup(html, "html.parser")

        for element in soup(["script", "style", "nav", "footer"]):
            element.decompose()

        return soup.get_text(separator="\n", strip=True)

    else:

        raise ValueError(
            f"Unsupported document format: {extension}"
        )
