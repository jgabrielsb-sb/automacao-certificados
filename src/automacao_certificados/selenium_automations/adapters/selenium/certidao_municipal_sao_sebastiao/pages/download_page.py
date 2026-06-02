import base64
import tempfile
import time
from pathlib import Path

from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.common.exceptions import TimeoutException

from selenium_package.interfaces import BaseExecutor
from selenium_package.actions import *
from selenium_package.executors import *

from automacao_certificados.selenium_package_extension.actions import SelectOptionByText
from automacao_certificados.selenium_automations.core.interfaces import DownloadPagePort
from automacao_certificados.selenium_automations.core.models import dto_document
from automacao_certificados.selenium_automations.utils.utils import (
    format_cnpj,
    validate_cnpj,
    validate_document_file,
)
from automacao_certificados.selenium_automations.adapters.selenium.exceptions import (
    CertidaoNaoDisponivelException,
    CNPJNotFoundException,
    IncorrectCNPJException,
)
from automacao_certificados.selenium_automations.adapters.extractors import (
    CertificadoSaoSebastiaoExtractor,
)
from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_sao_sebastiao.locators import (
    locators,
)

FINALIDADE_OPTION_TEXT = "7 - Auditoria"


class DownloadPage(DownloadPagePort):
    def __init__(self, driver: WebDriver):
        self.driver = driver

    def _redirect_to_page_executor(self) -> BaseExecutor:
        action = RedirectToPage(self.driver, locators.URL)
        return RetryActionUntilPageTitleContains(
            action=action,
            desired_page_title=locators.DESIRED_PAGE_TITLE,
        )

    def _click_certidao_negativa_executor(self) -> BaseExecutor:
        btn = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable(locators.BTN_CERTIDAO_NEGATIVA_LOCATOR)
        )
        action = ClickOnElement(self.driver, btn)
        return DefaultExecutor(action=action)

    def _insert_cnpj_executor(self, cnpj: str) -> BaseExecutor:
        cnpj_input = WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(locators.INPUT_CNPJ_LOCATOR)
        )
        action = InsertText(self.driver, cnpj_input, cnpj)
        return RetryActionUntilElementContainsAPropertyValue(
            action=action,
            web_element=cnpj_input,
            property_name="value",
            property_value=format_cnpj(cnpj),
        )

    def _select_finalidade_executor(self) -> BaseExecutor:
        select_element = WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(locators.SELECT_FINALIDADE_LOCATOR)
        )

        select = Select(select_element)
        option_text = FINALIDADE_OPTION_TEXT
        available_options = [option.text.strip() for option in select.options]
        if option_text not in available_options:
            for candidate in available_options:
                if "7" in candidate and "auditoria" in candidate.lower():
                    option_text = candidate
                    break

        action = SelectOptionByText(
            self.driver,
            select_element,
            option_text,
        )
        return DefaultExecutor(action=action)

    def _click_emitir_certidao_executor(self) -> BaseExecutor:
        btn = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable(locators.BTN_EMITIR_CERTIDAO_LOCATOR)
        )
        action = ClickOnElement(self.driver, btn)
        return DefaultExecutor(action=action)

    def _setup_download_dir(self) -> Path:
        download_dir = Path(tempfile.mkdtemp(prefix="certidao_sao_sebastiao_"))
        self.driver.execute_cdp_cmd(
            "Browser.setDownloadBehavior",
            {
                "behavior": "allow",
                "downloadPath": str(download_dir),
                "eventsEnabled": True,
            },
        )
        self.download_dir = download_dir
        return self.download_dir

    def _wait_for_pdf(self, download_dir: Path, timeout: int = 60) -> str:
        deadline = time.time() + timeout
        while time.time() < deadline:
            time.sleep(1)
            pdfs = list(download_dir.glob("*.pdf"))
            in_progress = list(download_dir.glob("*.crdownload"))
            if pdfs and not in_progress:
                return base64.b64encode(pdfs[0].read_bytes()).decode()
        raise TimeoutException(
            f"PDF not downloaded to {download_dir} within {timeout}s"
        )

    def _switch_to_new_window_if_opened(self, initial_handles: list[str]) -> None:
        current_handles = self.driver.window_handles
        if len(current_handles) > len(initial_handles):
            new_handle = [handle for handle in current_handles if handle not in initial_handles][-1]
            self.driver.switch_to.window(new_handle)

    def _check_errors_after_emit(self, cnpj: str, timeout: int = 5) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.driver.find_elements(*locators.ERROR_CNPJ_NAO_ENCONTRADO_LOCATOR):
                raise CNPJNotFoundException(cnpj_value=cnpj)
            if self.driver.find_elements(*locators.ERROR_CERTIDAO_NAO_DISPONIVEL_LOCATOR):
                raise CertidaoNaoDisponivelException(cnpj_value=cnpj)
            time.sleep(0.5)

    def _get_certificado_base64_pdf(self, cnpj: str, initial_handles: list[str]) -> str:
        self._setup_download_dir()
        self._click_emitir_certidao_executor().run()
        self._check_errors_after_emit(cnpj)
        self._switch_to_new_window_if_opened(initial_handles)

        base64_str = self._wait_for_pdf(self.download_dir)
        validate_document_file(base64_str)
        return base64_str

    def run(self, cnpj: str) -> tuple[dto_document.DocumentExtracted, str]:
        try:
            cnpj = validate_cnpj(cnpj)
        except Exception:
            raise IncorrectCNPJException(cnpj_value=cnpj)

        initial_handles = list(self.driver.window_handles)

        self._redirect_to_page_executor().run()
        self._click_certidao_negativa_executor().run()
        self._insert_cnpj_executor(cnpj).run()
        self._select_finalidade_executor().run()

        base64_pdf = self._get_certificado_base64_pdf(
            cnpj=cnpj,
            initial_handles=initial_handles,
        )
        document_extracted = CertificadoSaoSebastiaoExtractor(base64_pdf=base64_pdf).run()
        return document_extracted, base64_pdf
