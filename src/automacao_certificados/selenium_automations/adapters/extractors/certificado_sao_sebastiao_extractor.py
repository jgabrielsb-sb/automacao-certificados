import base64
import re
from datetime import date, datetime
from io import BytesIO

import pdfplumber

from automacao_certificados.selenium_automations.core.interfaces import DocumentExtractorPort
from automacao_certificados.selenium_automations.core.models import dto_supplier
from automacao_certificados.selenium_automations.core.exceptions import ErrorExtractingDataException


class CertificadoSaoSebastiaoExtractor(DocumentExtractorPort):
    """
    Extractor for the Certidão Negativa de Débitos from São Sebastião (iiBrasil portal).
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
            match = re.search(
                r"CONTRIBUINTE:[\s\S]*?CPF/CNPJ:\s*(\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})",
                text,
                re.IGNORECASE,
            )
            if not match:
                raise ValueError("CNPJ not found in PDF text")
            return match.group(1)
        except Exception as exc:
            raise ErrorExtractingDataException("cnpj", exc)

    def get_supplier(self) -> dto_supplier.Supplier:
        return dto_supplier.Supplier(cnpj=self._get_supplier_cnpj())

    def get_document_type(self) -> str:
        return "Certidão Negativa Municipal"

    def get_identifier(self) -> str:
        """
        In São Sebastião PDFs this is the certificate number (Nº).
        Example: CND-4399/2026
        """
        try:
            text = self._load_pdf_text()

            match = re.search(
                r"N[ºo°]:\s*(CND-\d+/\d{4})",
                text,
                re.IGNORECASE,
            )
            if match:
                return match.group(1).strip()

            match = re.search(
                r"Chave:\s*(\S+)",
                text,
                re.IGNORECASE,
            )
            if match:
                return match.group(1).strip()

            raise ValueError("identifier not found in PDF text")
        except Exception as exc:
            raise ErrorExtractingDataException("identifier", exc)

    def get_expiration_date(self) -> date:
        """
        In São Sebastião PDFs this is the validity date.
        Example: Esta certidão é válida até 02/07/2026
        """
        try:
            text = self._load_pdf_text()

            match = re.search(
                r"v[aá]lida\s+at[eé]\s+(\d{2}/\d{2}/\d{4})",
                text,
                re.IGNORECASE,
            )
            if match:
                return datetime.strptime(match.group(1), "%d/%m/%Y").date()

            raise ValueError("expiration date not found in PDF text")
        except Exception as exc:
            raise ErrorExtractingDataException("expiration_date", exc)
