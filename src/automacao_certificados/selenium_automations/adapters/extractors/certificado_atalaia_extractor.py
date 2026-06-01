from automacao_certificados.selenium_automations.core.interfaces import DocumentExtractorPort
from automacao_certificados.selenium_automations.core.models import *
from automacao_certificados.selenium_automations.core.exceptions import *

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver

from datetime import date, datetime


class CertificadoAtalaiaExtractor(DocumentExtractorPort):
    def __init__(self, driver: WebDriver):
        if not isinstance(driver, WebDriver):
            raise ValueError("driver must be a WebDriver")
        self.driver = driver

    def _get_supplier_cnpj(self) -> str:
        try:
            cnpj = WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//td[contains(., 'CPF/CNPJ')]/font[@class='prefeitura']")
                )
            ).text.strip()
            return cnpj
        except Exception as e:
            raise ErrorExtractingDataException("cnpj", e)

    def get_supplier(self) -> dto_supplier.Supplier:
        return dto_supplier.Supplier(cnpj=self._get_supplier_cnpj())

    def get_document_type(self) -> str:
        return "Certidão Negativa Municipal"

    def get_identifier(self) -> str:
        try:
            identifier = WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//strong[contains(., 'Documento')]/ancestor::tr/following-sibling::tr[1]/td[1]/font[@class='prefeitura']")
                )
            ).text.strip()
            return identifier
        except Exception as e:
            raise ErrorExtractingDataException("identifier", e)

    def get_expiration_date(self) -> date:
        try:
            date_text = WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//strong[contains(., 'Data de Validade')]/ancestor::tr/following-sibling::tr[1]/td[last()]/font[@class='prefeitura']")
                )
            ).text.strip()
            return datetime.strptime(date_text, "%d/%m/%Y").date()
        except Exception as e:
            raise ErrorExtractingDataException("expiration_date", e)
