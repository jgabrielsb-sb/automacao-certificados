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


SALVADOR_HTML = """<html><head><style type="text/css">
    .centraliza { text-align: center; }
    .justifica { text-align: justify; }
</style></head>
<body>
    <form name="frmFPC">
        <table width="640" border="0" align="center">
            <tbody>
                <tr><td class="centraliza">
                    <font size="5">Prefeitura Municipal do Salvador - PMS<br></font>
                </td></tr>
            </tbody>
        </table>
        <table width="638" border="0" align="center" class="conteudo">
            <tbody><tr><td>
                <table width="621" border="0" align="center" class="conteudo">
                    <tbody>
                        <tr class="conteudo">
                            <td width="105"><font color="#000000" size="2">Razão Social:</font></td>
                            <td width="506" valign="top"><font color="#000000" size="2">NOVONOR S.A - EM RECUPERACAO JUDICIAL</font></td>
                        </tr>
                        <tr class="conteudo">
                            <td width="105"><font color="#000000" size="2">CNPJ:</font></td>
                            <td width="506" valign="top"><font color="#000000" size="2">05.144.757/0001-72</font></td>
                        </tr>
                        <tr class="conteudo">
                            <td width="105" height="64" valign="top"><font color="#000000" size="2">Endereço:</font></td>
                            <td width="506" valign="top"><font color="#000000" size="2">AVENIDA LUIS VIANA Nº 2.841 - PARALELA, SALVADOR/BA - CEP: 41730900</font></td>
                        </tr>
                        <tr class="conteudo">
                            <td width="180"><font color="#000000" size="2">Número da Certidão:</font></td>
                            <td width="506" valign="top"><font color="#000000" size="2">4309144</font></td>
                        </tr>
                        <tr class="conteudo justifica">
                            <td height="182" colspan="3" valign="top">
                                <font color="#000000" size="2">
                                    <br>
                                    É certificado que não constam pendências em nome do sujeito passivo acima identificado.<br><br>
                                    Certidão emitida às 12:08:00 horas do dia 01/06/2026.<br>
                                    Válida até dia 30/08/2026.
                                    <br>
                                </font>
                            </td>
                        </tr>
                    </tbody>
                </table>
                <table>
                    <tbody>
                        <tr class="conteudo">
                            <td width="224"><font color="#000000" size="2">Código de controle da certidão:</font></td>
                            <td width="396" valign="top"><b><font color="#000000" size="2">03D7.C8D5.6C6E.5D52.DD3D.CFB4.A8A7.3BF0</font></b></td>
                        </tr>
                    </tbody>
                </table>
            </td></tr></tbody>
        </table>
    </form>
</body></html>"""


class TestCertificadoSalvadorExtractor:
    def test_if_raises_value_error_if_driver_is_not_a_web_driver(self):
        with pytest.raises(ValueError) as e:
            CertificadoSalvadorExtractor(driver="not_a_web_driver")
        assert "driver" in str(e.value)

    def test_if_get_supplier_name_raises_error_extracting_data_exception_if_error_extracting_data(
        self, monkeypatch
    ):
        def mock_until(self, condition):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_until)

        extractor = CertificadoSalvadorExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor._get_supplier_name()

        assert "razao_social" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_supplier_cnpj_raises_error_extracting_data_exception_if_error_extracting_data(
        self, monkeypatch
    ):
        def mock_until(self, condition):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_until)

        extractor = CertificadoSalvadorExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor._get_supplier_cnpj()

        assert "cnpj" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_expiration_date_raises_error_extracting_data_exception_if_error_extracting_data(
        self, monkeypatch
    ):
        def mock_until(self, condition):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_until)

        extractor = CertificadoSalvadorExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor.get_expiration_date()

        assert "expiration_date" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_supplier_returns_correct_supplier(self):
        extractor = CertificadoSalvadorExtractor(driver=Mock(spec=WebDriver))
        extractor._get_supplier_name = types.MethodType(lambda self: "Test Supplier", extractor)
        extractor._get_supplier_cnpj = types.MethodType(lambda self: "Test CNPJ", extractor)

        supplier = extractor.get_supplier()

        assert isinstance(supplier, dto_supplier.Supplier)
        assert supplier.cnpj == "Test CNPJ"

    def test_if_get_document_type_returns_correct_document_type(self):
        extractor = CertificadoSalvadorExtractor(driver=Mock(spec=WebDriver))
        assert extractor.get_document_type() == "Certidão Negativa Municipal"


class TestCertificadoSalvadorExtractorRun:
    def test_success_cases(self):
        from selenium import webdriver

        driver = webdriver.Chrome()
        driver.get("data:text/html;charset=utf-8," + quote(SALVADOR_HTML))

        extractor = CertificadoSalvadorExtractor(driver=driver)
        document = extractor.run()

        assert document.supplier.cnpj == "05.144.757/0001-72"
        assert document.document_type == "Certidão Negativa Municipal"
        assert document.identifier == "4309144"
        assert document.expiration_date == date(2026, 8, 30)

        driver.quit()
