import base64
from datetime import date
from pathlib import Path

import pytest

from automacao_certificados.selenium_automations.adapters.extractors import (
    CertificadoSaoSebastiaoExtractor,
)


class TestCertificadoSaoSebastiaoExtractor:
    def test_if_raises_value_error_if_not_str(self):
        with pytest.raises(ValueError):
            CertificadoSaoSebastiaoExtractor(base64_pdf=123)

    def test_if_raises_value_error_if_empty_string(self):
        with pytest.raises(ValueError):
            CertificadoSaoSebastiaoExtractor(base64_pdf="")

    def test_if_raises_value_error_if_invalid_base64_string(self):
        with pytest.raises(ValueError):
            CertificadoSaoSebastiaoExtractor(base64_pdf="invalid base64 string")

    def test_if_raises_value_error_if_not_valid_pdf_file(self):
        with pytest.raises(ValueError):
            CertificadoSaoSebastiaoExtractor(
                base64_pdf=base64.b64encode(b"not a valid pdf file").decode("utf-8")
            )


class TestCertificadoSaoSebastiaoExtractorWithRealPdf:
    def test_if_returns_correct_data_from_real_pdf_1(self):
        path = Path("tests/data/certificados/certificados_sao_sebastiao/certidao_sao_sebastiao_1.pdf")

        with open(path, "rb") as pdf_file:
            base64_str = base64.b64encode(pdf_file.read()).decode("utf-8")

        extractor = CertificadoSaoSebastiaoExtractor(base64_pdf=base64_str)
        assert extractor.get_document_type() == "Certidão Negativa Municipal"
        assert extractor.get_identifier() == "CND-4399/2026"
        assert extractor.get_expiration_date() == date(2026, 7, 2)
        assert extractor.get_supplier().cnpj == "67.061.468/0001-67"
