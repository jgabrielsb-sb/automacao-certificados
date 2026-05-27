from automacao_certificados.selenium_automations.core.interfaces import DocumentExtractorPort
from automacao_certificados.selenium_automations.core.models import *
from automacao_certificados.selenium_automations.core.exceptions import *

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.remote.webdriver import WebDriver

from datetime import date, datetime
import re


class CertificadoPalmeiraDosIndiosExtractor(DocumentExtractorPort):
    """
    Extractor for the Certidão Negativa de Débitos from Palmeira dos Índios.
    """
    def __init__(
        self,
        driver: WebDriver,
    ):
        if not isinstance(driver, WebDriver):
            raise ValueError("driver must be a WebDriver")

        self.driver = driver

    def _get_supplier_name(self) -> str:
        try:
            patterns = [
                "//td[contains(., 'Nome do econômico:')]/following-sibling::td",
                "//td[contains(., 'Nome do econômico:')]",
                "//td[contains(., 'Nome empresarial:')]/following-sibling::td",
                "//td[contains(., 'Nome empresarial:')]",
            ]

            for pattern in patterns:
                try:
                    element = WebDriverWait(self.driver, 2).until(
                        EC.presence_of_element_located((By.XPATH, pattern))
                    )
                    text = element.text.strip()

                    if ':' in text:
                        text = text.split(':', 1)[-1].strip()

                    if text:
                        return text
                except:
                    continue

            raise ValueError("Could not find supplier name")
        except Exception as e:
            raise ErrorExtractingDataException("supplier_name", e)

    def _get_supplier_cnpj(self) -> str:
        try:
            patterns = [
                "//td[contains(., 'CPF/CNPJ:')]/following-sibling::td",
                "//td[contains(., 'CPF/CNPJ:')]",
            ]

            for pattern in patterns:
                try:
                    element = WebDriverWait(self.driver, 2).until(
                        EC.presence_of_element_located((By.XPATH, pattern))
                    )
                    text = element.text.strip()

                    if ':' in text:
                        text = text.split(':', 1)[-1].strip()

                    cnpj = re.sub(r'\s+', '', text)
                    if cnpj:
                        return cnpj
                except:
                    continue

            raise ValueError("Could not find CNPJ")
        except Exception as e:
            raise ErrorExtractingDataException("cnpj", e)

    def get_supplier(self) -> dto_supplier.Supplier:
        supplier_cnpj = self._get_supplier_cnpj()

        return dto_supplier.Supplier(
            cnpj=supplier_cnpj,
        )

    def get_document_type(self) -> str:
        return "Certidão Negativa Municipal"

    def get_identifier(self) -> str:
        try:
            patterns = [
                "//td[contains(., 'Número:')]/following-sibling::td",
                "//td[contains(., 'Número:')]",
            ]

            for pattern in patterns:
                try:
                    element = WebDriverWait(self.driver, 2).until(
                        EC.presence_of_element_located((By.XPATH, pattern))
                    )
                    text = element.text.strip()

                    if ':' in text:
                        text = text.split(':', 1)[-1].strip()

                    if text:
                        return text
                except:
                    continue

            raise ValueError("Could not find identifier")
        except Exception as e:
            raise ErrorExtractingDataException("identifier", e)

    def get_expiration_date(self) -> date:
        try:
            patterns = [
                "//td[contains(., 'Validade:')]/following-sibling::td",
                "//td[contains(., 'Validade:')]",
            ]

            validade_text = None
            for pattern in patterns:
                try:
                    element = WebDriverWait(self.driver, 2).until(
                        EC.presence_of_element_located((By.XPATH, pattern))
                    )
                    text = element.text.strip()

                    if ':' in text:
                        text = text.split(':', 1)[-1].strip()

                    if text:
                        validade_text = text
                        break
                except:
                    continue

            if not validade_text:
                raise ValueError("Could not find validity date")

            date_pattern = r'\d{2}/\d{2}/\d{4}'
            dates = re.findall(date_pattern, validade_text)

            if dates:
                expiration_date_str = dates[-1]
                return datetime.strptime(expiration_date_str, "%d/%m/%Y").date()
            else:
                raise ValueError(f"Could not find date pattern in: {validade_text}")
        except Exception as e:
            raise ErrorExtractingDataException("expiration_date", e)
