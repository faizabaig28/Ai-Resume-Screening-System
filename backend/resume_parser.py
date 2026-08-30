import os

from PyPDF2 import PdfReader
from docx import Document


# ============================================================
# RESUME PARSER
# ============================================================

def extract_text_from_pdf(file_path):
    """
    Extract text from a PDF resume.
    """

    text = ""

    try:
        reader = PdfReader(file_path)

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    except Exception as error:

        print("PDF extraction error:", error)

        return ""

    return text.strip()


def extract_text_from_docx(file_path):
    """
    Extract text from a DOCX resume.
    """

    text = ""

    try:
        document = Document(file_path)

        for paragraph in document.paragraphs:

            if paragraph.text.strip():

                text += paragraph.text + "\n"

    except Exception as error:

        print("DOCX extraction error:", error)

        return ""

    return text.strip()


def extract_resume_text(file_path):
    """
    Automatically detect the resume format
    and extract its text.
    """

    if not os.path.exists(file_path):

        print(
            "Resume file not found:",
            file_path
        )

        return ""


    extension = os.path.splitext(
        file_path
    )[1].lower()


    # --------------------------------------------------------
    # PDF
    # --------------------------------------------------------

    if extension == ".pdf":

        return extract_text_from_pdf(
            file_path
        )


    # --------------------------------------------------------
    # DOCX
    # --------------------------------------------------------

    elif extension == ".docx":

        return extract_text_from_docx(
            file_path
        )


    # --------------------------------------------------------
    # Unsupported format
    # --------------------------------------------------------

    else:

        print(
            "Unsupported resume format:",
            extension
        )

        return ""


# ============================================================
# TEST THE PARSER
# ============================================================

if __name__ == "__main__":

    test_file = input(
        "Enter the full path of a PDF or DOCX resume: "
    ).strip().strip('"')


    extracted_text = extract_resume_text(
        test_file
    )


    print("\n")
    print("=" * 60)
    print("EXTRACTED RESUME TEXT")
    print("=" * 60)


    if extracted_text:

        print(extracted_text)

    else:

        print(
            "No text could be extracted from this resume."
        )


    print("=" * 60)