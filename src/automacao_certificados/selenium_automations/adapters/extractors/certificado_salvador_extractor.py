from automacao_certificados.selenium_automations.core.interfaces import DocumentExtractorPort
from automacao_certificados.selenium_automations.core.models import *
from automacao_certificados.selenium_automations.core.exceptions import *

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver

from datetime import date, datetime
import re


class CertificadoSalvadorExtractor(DocumentExtractorPort):
    def __init__(self, driver: WebDriver):
        if not isinstance(driver, WebDriver):
            raise ValueError("driver must be a WebDriver")
        self.driver = driver

    def _get_supplier_name(self) -> str:
        try:
            rows = WebDriverWait(self.driver, 3).until(
                EC.presence_of_all_elements_located(
                    (By.XPATH, "//table[@class='conteudo']//tr[@class='conteudo']")
                )
            )
            # First row: Razão Social label + value
            for row in rows:
                label = row.find_elements(By.XPATH, ".//td[1]/font")
                if label and "Razão Social" in label[0].text:
                    value = row.find_element(By.XPATH, ".//td[2]/font")
                    return value.text.strip()
            raise Exception("Razão Social row not found")
        except Exception as e:
            raise ErrorExtractingDataException("razao_social", e)

    def _get_supplier_cnpj(self) -> str:
        try:
            rows = WebDriverWait(self.driver, 3).until(
                EC.presence_of_all_elements_located(
                    (By.XPATH, "//table[@class='conteudo']//tr[@class='conteudo']")
                )
            )
            for row in rows:
                label = row.find_elements(By.XPATH, ".//td[1]/font")
                if label and "CNPJ" in label[0].text:
                    value = row.find_element(By.XPATH, ".//td[2]/font")
                    return value.text.strip()
            raise Exception("CNPJ row not found")
        except Exception as e:
            raise ErrorExtractingDataException("cnpj", e)

    def get_supplier(self) -> dto_supplier.Supplier:
        return dto_supplier.Supplier(
            cnpj=self._get_supplier_cnpj(),
        )

    def get_document_type(self) -> str:
        return "Certidão Negativa Municipal"

    def get_identifier(self) -> str:
        try:
            rows = WebDriverWait(self.driver, 3).until(
                EC.presence_of_all_elements_located(
                    (By.XPATH, "//table[@class='conteudo']//tr[@class='conteudo']")
                )
            )
            for row in rows:
                label = row.find_elements(By.XPATH, ".//td[1]/font")
                if label and "Número da Certidão" in label[0].text:
                    value = row.find_element(By.XPATH, ".//td[2]/font")
                    return value.text.strip()
            raise Exception("Número da Certidão row not found")
        except Exception as e:
            raise ErrorExtractingDataException("identifier", e)

    def get_expiration_date(self) -> date:
        try:
            text = WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//tr[contains(@class,'justifica')]/td/font")
                )
            ).text
            match = re.search(r"Válida até dia (\d{2}/\d{2}/\d{4})", text)
            if not match:
                raise Exception("Expiration date pattern not found in: " + text)
            return datetime.strptime(match.group(1), "%d/%m/%Y").date()
        except Exception as e:
            raise ErrorExtractingDataException("expiration_date", e)
