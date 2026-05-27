import base64
import re
from datetime import datetime, date
from io import BytesIO

import pdfplumber

from automacao_certificados.selenium_automations.core.interfaces import DocumentExtractorPort
from automacao_certificados.selenium_automations.core.models import dto_supplier
from automacao_certificados.selenium_automations.core.exceptions import ErrorExtractingDataException


class CertificadoCaruaruExtractor(DocumentExtractorPort):
    """
    Extractor for the Certidão Negativa de Débitos Imobiliários from Município de Caruaru.
    Accepts ONLY a base64 string representing a PDF.
    """

    def __init__(self, base64_pdf: str):
        if not isinstance(base64_pdf, str):
            raise ValueError("base64_pdf must be a string")
        if not base64_pdf.strip():
            raise ValueError("base64_pdf string is empty")

        try:
            pdf_bytes = base64.b64decode(base64_pdf.encode("ascii"))
        except Exception as exc:
            raise ValueError("Invalid base64 PDF string") from exc

        if not pdf_bytes.startswith(b"%PDF"):
            raise ValueError("Decoded data is not a valid PDF file")

        self._pdf_bytes = pdf_bytes
        self._pdf_text: str | None = None

    def _load_pdf_text(self) -> str:
        if self._pdf_text is not None:
            return self._pdf_text

        with pdfplumber.open(BytesIO(self._pdf_bytes)) as pdf:
            self._pdf_text = "\n".join(page.extract_text() or "" for page in pdf.pages)

        return self._pdf_text

    def _get_supplier_cnpj(self) -> str:
        try:
            text = self._load_pdf_text()
            m = re.search(r"\b(\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})\b", text)
            if not m:
                raise ValueError("CNPJ not found in PDF text")
            return m.group(1)
        except Exception as exc:
            raise ErrorExtractingDataException("cnpj", exc)

    def get_supplier(self) -> dto_supplier.Supplier:
        return dto_supplier.Supplier(cnpj=self._get_supplier_cnpj())

    def get_document_type(self) -> str:
        return "Certidão Negativa Municipal"

    def get_identifier(self) -> str:
        """
        In Caruaru PDFs this is the authentication hash at the bottom.
        Example: F9C4E14278C672A4182AFE7B047D4CDB53E055EF
        """
        try:
            text = self._load_pdf_text()
            m = re.search(r"\b([A-F0-9]{32,})\b", text, re.IGNORECASE)
            if not m:
                raise ValueError("identifier not found in PDF text")
            return m.group(1).upper()
        except Exception as exc:
            raise ErrorExtractingDataException("identifier", exc)

    def get_expiration_date(self) -> date:
        """
        In Caruaru PDFs this is the 'Validade' field.
        Example: 25/07/2026
        """
        try:
            text = self._load_pdf_text()
            m = re.search(r"Validade:\s*(\d{2}/\d{2}/\d{4})", text, re.IGNORECASE)
            if m:
                return datetime.strptime(m.group(1), "%d/%m/%Y").date()

            all_dates = re.findall(r"\b(\d{2}/\d{2}/\d{4})\b", text)
            if all_dates:
                parsed = [datetime.strptime(d, "%d/%m/%Y").date() for d in all_dates]
                return max(parsed)

            raise ValueError("expiration date not found in PDF text")
        except Exception as exc:
            raise ErrorExtractingDataException("expiration_date", exc)
