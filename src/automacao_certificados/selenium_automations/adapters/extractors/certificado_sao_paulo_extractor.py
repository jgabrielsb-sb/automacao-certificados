import base64
import re
from datetime import datetime, date
from io import BytesIO

import pdfplumber

from automacao_certificados.selenium_automations.core.interfaces import DocumentExtractorPort
from automacao_certificados.selenium_automations.core.models import dto_supplier
from automacao_certificados.selenium_automations.core.exceptions import ErrorExtractingDataException


class CertificadoSaoPauloExtractor(DocumentExtractorPort):
    """
    Extractor for the Certidão Conjunta de Débitos de Tributos Mobiliários from São Paulo.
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
            # Example: CPF/CNPJ Raiz: 39.549.075/
            m = re.search(r"CPF/CNPJ\s+Raiz:\s*(\d{2}\.\d{3}\.\d{3}/)", text, re.IGNORECASE)
            if not m:
                raise ValueError("CNPJ Raiz not found in PDF text")
            return m.group(1)
        except Exception as exc:
            raise ErrorExtractingDataException("cnpj", exc)

    def get_supplier(self) -> dto_supplier.Supplier:
        return dto_supplier.Supplier(cnpj=self._get_supplier_cnpj())

    def get_document_type(self) -> str:
        return "Certidão Negativa Municipal"

    def get_identifier(self) -> str:
        """
        In São Paulo PDFs this is the 'Certidão Número'.
        Example: 0952430 - 2026
        """
        try:
            text = self._load_pdf_text()
            m = re.search(r"Certid[aã]o\s+N[uú]mero:\s*(\d+\s*-\s*\d+)", text, re.IGNORECASE)
            if not m:
                raise ValueError("Certidão Número not found in PDF text")
            return m.group(1).strip()
        except Exception as exc:
            raise ErrorExtractingDataException("identifier", exc)

    def get_expiration_date(self) -> date:
        """
        In São Paulo PDFs this is the 'Validade' field.
        Example: 17/11/2026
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
