import pytest

from pathlib import Path
import base64

from datetime import date

from automacao_certificados.selenium_automations.core.exceptions import *
from automacao_certificados.selenium_automations.core.models import *
from automacao_certificados.selenium_automations.adapters.extractors import *


class TestCertificadoSaoPauloExtractor:
    def test_if_raises_value_error_if_not_str(self):
        with pytest.raises(ValueError):
            CertificadoSaoPauloExtractor(base64_pdf=123)

    def test_if_raises_value_error_if_empty_string(self):
        with pytest.raises(ValueError):
            CertificadoSaoPauloExtractor(base64_pdf="")

    def test_if_raises_value_error_if_invalid_base64_string(self):
        with pytest.raises(ValueError):
            CertificadoSaoPauloExtractor(base64_pdf="invalid base64 string")

    def test_if_raises_value_error_if_not_valid_pdf_file(self):
        with pytest.raises(ValueError):
            CertificadoSaoPauloExtractor(base64_pdf=base64.b64encode(b"not a valid pdf file").decode("utf-8"))


class TestCertificadoSaoPauloExtractorWithRealPdf:
    def test_if_returns_correct_data_from_real_pdf_1(self):
        path = Path("tests/data/certificados/certificados_sao_paulo/certidao_sao_paulo_1.pdf")

        with open(path, "rb") as f:
            base64_str = base64.b64encode(f.read()).decode("utf-8")

        extractor = CertificadoSaoPauloExtractor(base64_pdf=base64_str)
        assert extractor.get_document_type() == "Certidão Negativa Municipal"
        assert extractor.get_identifier() == "0952430 - 2026"
        assert extractor.get_expiration_date() == date(2026, 11, 17)
        assert extractor.get_supplier().cnpj == "39.549.075/"

    def test_if_returns_correct_data_from_real_pdf_2(self):
        path = Path("tests/data/certificados/certificados_sao_paulo/certidao_sao_paulo_2.pdf")

        with open(path, "rb") as f:
            base64_str = base64.b64encode(f.read()).decode("utf-8")

        extractor = CertificadoSaoPauloExtractor(base64_pdf=base64_str)
        assert extractor.get_document_type() == "Certidão Negativa Municipal"
        assert extractor.get_identifier() == "0968835 - 2026"
        assert extractor.get_expiration_date() == date(2026, 11, 18)
        assert extractor.get_supplier().cnpj == "10.711.572/"

    def test_if_returns_correct_data_from_real_pdf_3(self):
        path = Path("tests/data/certificados/certificados_sao_paulo/certidao_sao_paulo_3.pdf")

        with open(path, "rb") as f:
            base64_str = base64.b64encode(f.read()).decode("utf-8")

        extractor = CertificadoSaoPauloExtractor(base64_pdf=base64_str)
        assert extractor.get_document_type() == "Certidão Negativa Municipal"
        assert extractor.get_identifier() == "0968826 - 2026"
        assert extractor.get_expiration_date() == date(2026, 11, 18)
        assert extractor.get_supplier().cnpj == "12.517.413/"
