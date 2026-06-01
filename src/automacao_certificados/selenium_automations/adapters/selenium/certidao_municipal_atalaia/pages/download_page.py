from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException

from selenium_package.interfaces import BaseExecutor
from selenium_package.actions import *
from selenium_package.executors import *

from automacao_certificados.selenium_automations.core.interfaces import *
from automacao_certificados.selenium_automations.core.models import dto_document
from automacao_certificados.selenium_automations.utils.utils import html_to_base64_pdf
from automacao_certificados.selenium_automations.adapters.extractors import CertificadoAtalaiaExtractor
from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_atalaia.locators import locators


class DownloadPageError(Exception):
    pass

class DownloadPage(DownloadPagePort):
    def __init__(self, driver: WebDriver):
        self.driver = driver

    def _redirect_to_page_executor(self) -> BaseExecutor:
        action = RedirectToPage(self.driver, locators.URL)
        executor = RetryActionUntilPageTitleContains(
            action=action,
            desired_page_title="Portal Do Contribuinte",
        )
        return executor

    def _click_contribuinte_radio_executor(self) -> BaseExecutor:
        label_radio_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.CONTRIBUINTE_RADIO_LOCATOR)
        )

        contribuinte_radio_input_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.CONTRIBUINTE_RADIO_INPUT_LOCATOR)
        )

        action = ClickOnElement(self.driver, label_radio_element)
        executor = RetryActionUntilElementContainsAPropertyValue(
            action=action,
            web_element=contribuinte_radio_input_element,
            property_name="checked",
            property_value="true",
        )
        return executor

    def _insert_cnpj_executor(self, cnpj: str) -> BaseExecutor:
        cnpj_input = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.CNPJ_INPUT_LOCATOR)
        )
        action = InsertText(self.driver, cnpj_input, cnpj)
        executor = RetryActionByMaxAttempts(
            action=action,
            max_attempts=3,
            # web_element=cnpj_input,
            # property_name="value",
            # property_value=cnpj,
        )
        return executor

    def _click_gerar_certidao_executor(self) -> BaseExecutor:
        btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(locators.BTN_GERAR_CERTIDAO_LOCATOR)
        )
        print(f"Gerar certidão button element: {btn}")
        action = ClickOnElement(self.driver, btn)
        executor = DefaultExecutor(action=action)
        return executor

    def _click_confirmar_executor(self) -> BaseExecutor:
        btn = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(locators.BTN_CONFIRMAR_LOCATOR)
        )
        action = ClickOnElement(self.driver, btn)
        executor = DefaultExecutor(action=action)
        return executor

    def _check_errors(self) -> None:
        
        div_alerta = WebDriverWait(self.driver, 2).until(
            EC.presence_of_element_located(locators.DIV_ALERTA_LOCATOR)
        )
        
        if div_alerta.text is not "":
            raise DownloadPageError(div_alerta.text)

    def _go_to_certidao_page_executor(self) -> BaseExecutor:
        action = GoToTabThatContainsTitle(
            web_instance=self.driver,
            desired_tab_title="Certidão Negativa",
        )
        executor = RetryActionUntilPageTitleContains(
            action=action,
            desired_page_title="Certidão Negativa",
        )
        return executor

    def _get_certificado_base64_pdf(self) -> str:
        certidao_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.CERTIDAO_TABLE_LOCATOR)
        )
        html = certidao_element.get_attribute("innerHTML")
        return html_to_base64_pdf(html=html)

    def run(self, cnpj: str) -> tuple[dto_document.DocumentExtracted, str]:
        self._redirect_to_page_executor().run()
        self._click_contribuinte_radio_executor().run()
        self._insert_cnpj_executor(cnpj).run()
        self._click_gerar_certidao_executor().run()
        self._click_confirmar_executor().run()
        self._check_errors()
        self._go_to_certidao_page_executor().run()
        base64_pdf = self._get_certificado_base64_pdf()
        document_extracted = CertificadoAtalaiaExtractor(self.driver).run()
        return document_extracted, base64_pdf
