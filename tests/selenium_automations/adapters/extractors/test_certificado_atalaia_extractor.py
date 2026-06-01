import pytest
from unittest.mock import Mock
import types
from urllib.parse import quote
from datetime import date

from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait

from automacao_certificados.selenium_automations.core.models import *
from automacao_certificados.selenium_automations.adapters.extractors import *
from automacao_certificados.selenium_automations.core.exceptions import *


ATALAIA_HTML = """<html><head>
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
    <title>Certidão Negativa de Débitos</title>
</head>
<body>
    <table width="800" border="0" cellspacing="0" cellpadding="5" align="center">
        <tbody>
            <tr>
                <td width="20%" colspan="2" height="30" align="center" bgcolor="#CCCCCC"><strong>Documento Nº</strong></td>
                <td width="20%" align="center" bgcolor="#CCCCCC"><strong>Código de Verificação</strong></td>
                <td width="20%" align="center" bgcolor="#CCCCCC"><strong>Data de Emissão</strong></td>
                <td width="20%" align="center" bgcolor="#CCCCCC"><strong>Data de Validade</strong></td>
            </tr>
            <tr>
                <td colspan="2" height="30" align="center"><font class="prefeitura">8733</font></td>
                <td align="center"><font class="prefeitura">HMQI-ORFZ</font></td>
                <td align="center"><font class="prefeitura">01/06/2026</font></td>
                <td align="center"><font class="prefeitura">01/07/2026</font></td>
            </tr>
            <tr>
                <td height="30" colspan="5" align="center" bgcolor="#CCCCCC"><strong>IDENTIFICAÇÃO DO SUJEITO PASSIVO</strong></td>
            </tr>
            <tr>
                <td height="75%" colspan="4" valign="top">Proprietário Principal<br>
                    <font class="prefeitura">ATALAIA MINERAÇÃO INDUSTRIAL E COMERCIO LTDA</font></td>
                <td valign="top" colspan="1">CPF/CNPJ<br>
                    <font class="prefeitura">16.682.715/0001-01</font></td>
            </tr>
        </tbody>
    </table>
</body></html>"""


class TestCertificadoAtalaiaExtractor:
    def test_if_raises_value_error_if_driver_is_not_a_web_driver(self):
        with pytest.raises(ValueError) as e:
            CertificadoAtalaiaExtractor(driver="not_a_web_driver")
        assert "driver" in str(e.value)

    def test_if_get_supplier_cnpj_raises_error_extracting_data_exception_if_error_extracting_data(
        self, monkeypatch
    ):
        def mock_until(self, condition):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_until)

        extractor = CertificadoAtalaiaExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor._get_supplier_cnpj()

        assert "cnpj" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_identifier_raises_error_extracting_data_exception_if_error_extracting_data(
        self, monkeypatch
    ):
        def mock_until(self, condition):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_until)

        extractor = CertificadoAtalaiaExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor.get_identifier()

        assert "identifier" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_expiration_date_raises_error_extracting_data_exception_if_error_extracting_data(
        self, monkeypatch
    ):
        def mock_until(self, condition):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_until)

        extractor = CertificadoAtalaiaExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor.get_expiration_date()

        assert "expiration_date" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_supplier_returns_correct_supplier(self):
        extractor = CertificadoAtalaiaExtractor(driver=Mock(spec=WebDriver))
        extractor._get_supplier_cnpj = types.MethodType(lambda self: "Test CNPJ", extractor)

        supplier = extractor.get_supplier()

        assert isinstance(supplier, dto_supplier.Supplier)
        assert supplier.cnpj == "Test CNPJ"

    def test_if_get_document_type_returns_correct_document_type(self):
        extractor = CertificadoAtalaiaExtractor(driver=Mock(spec=WebDriver))
        assert extractor.get_document_type() == "Certidão Negativa Municipal"


class TestCertificadoAtalaiaExtractorRun:
    def test_success_cases(self):
        from selenium import webdriver

        driver = webdriver.Chrome()
        driver.get("data:text/html;charset=utf-8," + quote(ATALAIA_HTML))

        extractor = CertificadoAtalaiaExtractor(driver=driver)
        document = extractor.run()

        assert document.supplier.cnpj == "16.682.715/0001-01"
        assert document.document_type == "Certidão Negativa Municipal"
        assert document.identifier == "8733"
        assert document.expiration_date == date(2026, 7, 1)

        driver.quit()
