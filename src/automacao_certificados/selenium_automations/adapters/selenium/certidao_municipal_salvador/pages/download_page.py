from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException

from selenium_package.interfaces import BaseExecutor
from selenium_package.actions import *
from selenium_package.executors import *

from automacao_certificados.selenium_automations.core.interfaces import *
from automacao_certificados.selenium_automations.core.models import dto_document
from automacao_certificados.selenium_automations.utils.utils import validate_cnpj, html_to_base64_pdf
from automacao_certificados.selenium_automations.adapters.selenium.exceptions import IncorrectCNPJException
from automacao_certificados.selenium_automations.core.models.interfaces.dto_image_processor import (
    ImageProcessorInput,
)
from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_salvador.locators import locators
from automacao_certificados.selenium_automations.adapters.extractors import CertificadoSalvadorExtractor

import base64

URL = 'https://www2.sefaz.salvador.ba.gov.br/servico/certidao-regularidade-fiscal-pj'


class ConsultaPageError(Exception):
    pass


class InvalidCaptchaException(Exception):
    pass


class ConsultaPage(ConsultaPagePort):
    def __init__(
        self,
        driver: WebDriver,
        image_processor: ImageProcessorPort,
    ):
        self.driver = driver
        self.image_processor = image_processor

    def _redirect_to_page_executor(self) -> BaseExecutor:
        action = RedirectToPage(self.driver, URL)
        executor = RetryActionUntilPageTitleContains(
            action=action,
            desired_page_title="Sefaz",
        )
        return executor

    def _switch_to_iframe(self) -> None:
        iframe_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.IFRAME_LOCATOR)
        )
        self.driver.switch_to.frame(iframe_element)

    def _insert_cnpj_executor(self, cnpj: str) -> BaseExecutor:
        cnpj_input_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.INPUT_CNPJ_LOCATOR)
        )
        action = InsertText(self.driver, cnpj_input_element, cnpj)
        executor = RetryActionUntilElementContainsAPropertyValue(
            action=action,
            web_element=cnpj_input_element,
            property_name="value",
            property_value=cnpj,
        )
        return executor

    def _get_captcha_b64s(self) -> list[str]:
        captcha_b64s = []
        captcha_imgs = WebDriverWait(self.driver, 20).until(
            EC.presence_of_all_elements_located(locators.IMAGE_CAPTCHA_LOCATOR)
        )

        print(f"Found {len(captcha_imgs)} captcha images")
        for captcha_img in captcha_imgs:
            png_bytes = captcha_img.screenshot_as_png
            captcha_b64 = base64.b64encode(png_bytes).decode("ascii")
            captcha_b64s.append(captcha_b64)

        return captcha_b64s

    def _get_captcha_text(self) -> str:
        captcha_b64s = self._get_captcha_b64s()
        captcha_chars = []

        for captcha_b64 in captcha_b64s:
            captcha_text = self.image_processor.get_text(
                ImageProcessorInput(base64_img=captcha_b64)
            ).text.strip()

            captcha_chars.append(captcha_text)

        return "".join(captcha_chars)

    def _fill_captcha_executor(self, captcha_text: str) -> BaseExecutor:
        captcha_input = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.INPUT_CAPTCHA_LOCATOR)
        )
        action = InsertText(self.driver, captcha_input, captcha_text)
        executor = RetryActionUntilElementContainsAPropertyValue(
            action=action,
            web_element=captcha_input,
            property_name="value",
            property_value=captcha_text,
        )
        return executor

    def _click_consultar_button_executor(self) -> BaseExecutor:
        consultar_button = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.BTN_CONSULTAR_LOCATOR)
        )
        action = ClickOnElement(self.driver, consultar_button)
        executor = DefaultExecutor(action=action)
        return executor

    def _is_error_present(self) -> bool:
        try:
            error_message = WebDriverWait(self.driver, 2).until(
                EC.presence_of_element_located(locators.ERROR_MESSAGE_LOCATOR)
            )
            return (
                error_message.text != "" 
                and
                "A Certidão Negativa foi emitida com sucesso" not in error_message.text 
            )
        except TimeoutException:
            return False
        except Exception as e:
            if "O código de segurança não confere" in str(e):
                raise InvalidCaptchaException("Invalid captcha error: the captcha value is not correct.")
            else:
                raise ConsultaPageError(f"Unexpected error on consulta page: {e}")

    def _get_error_message(self) -> str:
        error_message = WebDriverWait(self.driver, 2).until(
            EC.presence_of_element_located(locators.ERROR_MESSAGE_LOCATOR)
        )
        return error_message.text

    def run(self, cnpj: str) -> None:
        try:
            cnpj = validate_cnpj(cnpj)
        except Exception:
            raise IncorrectCNPJException(cnpj_value=cnpj)

        self._redirect_to_page_executor().run()
        self._switch_to_iframe()
        self._insert_cnpj_executor(cnpj).run()
        captcha_text = self._get_captcha_text()
        self._fill_captcha_executor(captcha_text).run()
        self._click_consultar_button_executor().run()
        is_error_present = self._is_error_present()
        print(f"Is error present: {is_error_present}")
        if is_error_present:

            error_message = self._get_error_message()
            print(f"Error message: {error_message}")
            if "O código de segurança não confere" in error_message:
                raise InvalidCaptchaException("Invalid captcha error: the captcha value is not correct.")
            else:
                raise ConsultaPageError(error_message)


class DownloadPage(DownloadPagePort):
    def __init__(self, driver: WebDriver):
        self.driver = driver

    def get_certificado_base64_pdf(self) -> str:
        certificado_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.CERTIFICADO_TABLE_LOCATOR)
        )
        html = certificado_element.get_attribute("innerHTML")
        return html_to_base64_pdf(html=html)

    def run(self) -> tuple[dto_document.DocumentExtracted, str]:
        import time
        print("Running download page")
        time.sleep(1000)
        base64_pdf = self.get_certificado_base64_pdf()
        document_extracted = CertificadoSalvadorExtractor(self.driver).run()
        print(document_extracted)
        return document_extracted, base64_pdf
