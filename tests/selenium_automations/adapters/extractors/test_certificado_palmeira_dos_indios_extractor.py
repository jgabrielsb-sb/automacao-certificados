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


class TestCertificadoPalmeiraDosIndiosExtractor:
    def test_if_raises_value_error_if_driver_is_not_a_web_driver(self):
        with pytest.raises(ValueError) as e:
            CertificadoPalmeiraDosIndiosExtractor(driver="not_a_web_driver")
        assert "driver" in str(e.value)

    def test_if_get_supplier_name_raises_error_extracting_data_exception_if_error_extracting_data(
        self,
        monkeypatch,
    ):
        def mock_webdriver_wait_until(by, timeout):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_webdriver_wait_until)

        extractor = CertificadoPalmeiraDosIndiosExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor._get_supplier_name()

        assert "supplier_name" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_supplier_cnpj_raises_error_extracting_data_exception_if_error_extracting_data(
        self,
        monkeypatch,
    ):
        def mock_webdriver_wait_until(by, timeout):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_webdriver_wait_until)

        extractor = CertificadoPalmeiraDosIndiosExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor._get_supplier_cnpj()

        assert "cnpj" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_identifier_raises_error_extracting_data_exception_if_error_extracting_data(
        self,
        monkeypatch,
    ):
        def mock_webdriver_wait_until(by, timeout):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_webdriver_wait_until)

        extractor = CertificadoPalmeiraDosIndiosExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor.get_identifier()

        assert "identifier" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_expiration_date_raises_error_extracting_data_exception_if_error_extracting_data(
        self,
        monkeypatch,
    ):
        def mock_webdriver_wait_until(by, timeout):
            raise Exception("Error extracting data")

        monkeypatch.setattr(WebDriverWait, "until", mock_webdriver_wait_until)

        extractor = CertificadoPalmeiraDosIndiosExtractor(driver=Mock(spec=WebDriver))

        with pytest.raises(ErrorExtractingDataException) as e:
            extractor.get_expiration_date()

        assert "expiration_date" in str(e.value)
        assert "Error extracting data" in str(e.value)

    def test_if_get_supplier_returns_correct_supplier(self):
        extractor = CertificadoPalmeiraDosIndiosExtractor(driver=Mock(spec=WebDriver))

        extractor._get_supplier_cnpj = types.MethodType(lambda self: "07.135.719/0001-89", extractor)

        supplier = extractor.get_supplier()

        assert isinstance(supplier, dto_supplier.Supplier)
        assert supplier.cnpj == "07.135.719/0001-89"

    def test_if_get_document_type_returns_correct_document_type(self):
        extractor = CertificadoPalmeiraDosIndiosExtractor(driver=Mock(spec=WebDriver))
        assert extractor.get_document_type() == "Certidão Negativa Municipal"


class TestCertificadoPalmeiraDosIndiosExtractorRun:
    def test_success_cases(self):
        from selenium import webdriver

        HTML_SOURCES = [
            # Standard table structure with labels and values in separate cells
            """\
            <html xmlns="http://www.w3.org/1999/xhtml">
            <head>
                <meta charset="utf-8">
                <title>Certidão Negativa de Débitos - Palmeira dos Índios</title>
            </head>
            <body>
                <div id="MvcViewerReportPanel">
                    <table>
                        <tbody>
                            <tr>
                                <td colspan="2" style="text-align: center;">
                                    <strong>ESTADO DE ALAGOAS</strong><br>
                                    <strong>PREFEITURA MUNICIPAL DE PALMEIRA DOS ÍNDIOS</strong><br>
                                    <strong>CERTIDÃO NEGATIVA DE DÉBITOS</strong>
                                </td>
                            </tr>
                            <tr>
                                <td><strong>Número:</strong></td>
                                <td>2874/2026</td>
                            </tr>
                            <tr>
                                <td><strong>Liberada:</strong></td>
                                <td>27/05/2026</td>
                            </tr>
                            <tr>
                                <td><strong>Validade:</strong></td>
                                <td>26/07/2026</td>
                            </tr>
                            <tr>
                                <td><strong>Processo:</strong></td>
                                <td>Não informado</td>
                            </tr>
                            <tr>
                                <td colspan="2"><strong>Dados do econômico:</strong></td>
                            </tr>
                            <tr>
                                <td><strong>Nome do econômico:</strong></td>
                                <td>SECRETARIA MUNICIPAL DE SAUDE DE PALMEIRA DOS INDIOS</td>
                            </tr>
                            <tr>
                                <td colspan="2"><strong>Informação empresarial:</strong></td>
                            </tr>
                            <tr>
                                <td><strong>Nome empresarial:</strong></td>
                                <td>SECRETARIA MUNICIPAL DE SAUDE DE PALMEIRA DOS INDIOS</td>
                            </tr>
                            <tr>
                                <td><strong>CPF/CNPJ:</strong></td>
                                <td>07.135.719/0001-89</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </body>
            </html>
            """,
            # Labels and values in same cell
            """\
            <html xmlns="http://www.w3.org/1999/xhtml">
            <head>
                <meta charset="utf-8">
                <title>Certidão Negativa de Débitos - Palmeira dos Índios</title>
            </head>
            <body>
                <div id="MvcViewerReportPanel">
                    <table>
                        <tbody>
                            <tr>
                                <td colspan="2" style="text-align: center;">
                                    <strong>CERTIDÃO NEGATIVA DE DÉBITOS</strong>
                                </td>
                            </tr>
                            <tr>
                                <td>Número: 2874/2026</td>
                                <td></td>
                            </tr>
                            <tr>
                                <td>Validade: 26/07/2026</td>
                                <td></td>
                            </tr>
                            <tr>
                                <td>Nome do econômico: SECRETARIA MUNICIPAL DE SAUDE DE PALMEIRA DOS INDIOS</td>
                                <td></td>
                            </tr>
                            <tr>
                                <td>CPF/CNPJ: 07.135.719/0001-89</td>
                                <td></td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </body>
            </html>
            """,
            # Stimulsoft report viewer structure (matches actual website output)
            """\
            <html xmlns="http://www.w3.org/1999/xhtml">
            <head>
                <style id="MvcViewerStyles" type="text/css" stimulsoft="stimulsoft">
                    .sa092a8ee{Font:bold 8pt Arial;border:0px;text-align:left;vertical-align:middle;}
                    .sb6838ca8{Font:8pt Arial;border:0px;text-align:left;vertical-align:middle;}
                    .s976b941d{Font:bold 12pt Arial;border:0px;text-align:center;vertical-align:middle;}
                </style>
            </head>
            <body>
                <div id="MvcViewer" style="background-color: white; height: 100%; width: 100%;">
                    <div id="MvcViewerReportPanel" class="stiJsViewerReportPanel">
                        <div class="stiJsViewerPage">
                            <table cellspacing="0" cellpadding="0" border="0">
                                <tbody>
                                    <tr>
                                        <td class="s976b941d" colspan="24">CERTIDÃO NEGATIVA DE DÉBITOS</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Número:</td>
                                        <td class="sb6838ca8">2874/2026</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Validade:</td>
                                        <td class="sb6838ca8">26/07/2026</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Nome do econômico:</td>
                                        <td class="sb6838ca8">SECRETARIA MUNICIPAL DE SAUDE DE PALMEIRA DOS INDIOS</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">CPF/CNPJ:</td>
                                        <td class="sb6838ca8">07.135.719/0001-89</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """,
            # Full Stimulsoft structure matching the actual PDF layout
            """\
            <html xmlns="http://www.w3.org/1999/xhtml">
            <head>
                <style id="MvcViewerStyles" type="text/css" stimulsoft="stimulsoft">
                    .sa092a8ee{Font:bold 8pt Arial;border:0px;text-align:left;vertical-align:middle;}
                    .sb6838ca8{Font:8pt Arial;border:0px;text-align:left;vertical-align:middle;}
                    .s976b941d{Font:bold 12pt Arial;border:0px;text-align:center;vertical-align:middle;}
                </style>
            </head>
            <body>
                <div id="MvcViewer" style="background-color: white; height: 100%; width: 100%;">
                    <div id="MvcViewerReportPanel" class="stiJsViewerReportPanel">
                        <div class="stiJsViewerPage">
                            <table cellspacing="0" cellpadding="0" border="0" style="width:718px;">
                                <tbody>
                                    <tr>
                                        <td class="s976b941d" colspan="24">
                                            ESTADO DE ALAGOAS<br>
                                            PREFEITURA MUNICIPAL DE PALMEIRA DOS ÍNDIOS<br>
                                            CERTIDÃO NEGATIVA DE DÉBITOS
                                        </td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Número:</td>
                                        <td class="sb6838ca8" colspan="23">2874/2026</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Liberada:</td>
                                        <td class="sb6838ca8" colspan="23">27/05/2026</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Validade:</td>
                                        <td class="sb6838ca8" colspan="23">26/07/2026</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Processo:</td>
                                        <td class="sb6838ca8" colspan="23">Não informado</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee" colspan="24">Dados do econômico:</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Nome do econômico:</td>
                                        <td class="sb6838ca8" colspan="23">SECRETARIA MUNICIPAL DE SAUDE DE PALMEIRA DOS INDIOS</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee" colspan="24">Informação empresarial:</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">Nome empresarial:</td>
                                        <td class="sb6838ca8" colspan="23">SECRETARIA MUNICIPAL DE SAUDE DE PALMEIRA DOS INDIOS</td>
                                    </tr>
                                    <tr>
                                        <td class="sa092a8ee">CPF/CNPJ:</td>
                                        <td class="sb6838ca8" colspan="23">07.135.719/0001-89</td>
                                    </tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """,
        ]

        driver = webdriver.Chrome()
        for html_source in HTML_SOURCES:
            driver.get("data:text/html;charset=utf-8," + quote(html_source))
            extractor = CertificadoPalmeiraDosIndiosExtractor(driver=driver)
            document = extractor.run()
            assert document.supplier.cnpj == "07.135.719/0001-89"
            assert document.document_type == "Certidão Negativa Municipal"
            assert document.identifier == "2874/2026"
            assert document.expiration_date == date(2026, 7, 26)
