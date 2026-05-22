from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import TimeoutException

from selenium_package.interfaces import BaseExecutor
from selenium_package.actions import *
from selenium_package.executors import *

from automacao_certificados.selenium_automations.core.models.interfaces.dto_image_processor import ImageProcessorInput
from automacao_certificados.selenium_automations.core.interfaces import *


import base64
import subprocess

from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_sao_paulo.locators import locators
from automacao_certificados.selenium_automations.utils.utils import format_cnpj

URL = 'https://duc.prefeitura.sp.gov.br/certidoes/forms_anonimo/frmConsultaEmissaoCertificado.aspx'


class ConsultaPage(ConsultaPagePort):
    def __init__(
        self, 
        driver: WebDriver,
        image_processor: ImageProcessorPort
    ):
        self.driver = driver
        self.image_processor = image_processor

    def redirect_to_page_executor(
        self
    ) -> BaseExecutor:
        """
        Executor to redirect to the Consulta page.
        To execute an executor the method 'run()' must be called.
        """
        DESIRED_PAGE_TITLE = "São Paulo"
        
        action = RedirectToPage(
            self.driver, 
            URL
        )

        executor = RetryActionUntilPageTitleContains(
            action=action,
            desired_page_title=DESIRED_PAGE_TITLE,
            wait_to_verify_condition=10
        )

        return executor

    def accept_cookies_executor(
        self
    ) -> BaseExecutor:
        """
        Executor to accept the cookies.
        To execute an executor the method 'run()' must be called.
        """
        
        shadow_root = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.SHADOW_ROOT_LOCATOR)
        ).shadow_root

        accept_cookies_element = WebDriverWait(shadow_root, 5).until(
            EC.presence_of_element_located(locators.ACCEPT_COOKIES_LOCATOR)
        )

        action = ClickOnElement(
            self.driver,
            accept_cookies_element
        )
        
        executor = DefaultExecutor(
            action=action
        )

        return executor

    def select_tipo_certidao(
        self
    ) -> None:
        """
        Executor to select the type of certificate.
        To execute an executor the method 'run()' must be called.
        """
        select_webelement = WebDriverWait(self.driver, 5).until(
            EC.presence_of_element_located(locators.SELECT_TIPO_CERTIDAO_LOCATOR)
        )

        Select(select_webelement).select_by_visible_text(
            "Certidão Tributária Mobiliária"
        )


    def insert_cnpj_executor(
        self,
        cnpj: str
    ) -> BaseExecutor:
        """
        Executor to insert the CNPJ.
        To execute an executor the method 'run()' must be called.
        """
        input_webelement = WebDriverWait(self.driver, 5).until(
            EC.presence_of_element_located(locators.INPUT_CNPJ_LOCATOR)
        )
        
        action = InsertText(
            self.driver,
            input_webelement,
            cnpj,
            using_js=True
        )

        executor = RetryActionUntilElementContainsAPropertyValue(
            action=action,
            web_element=input_webelement,
            property_name="value",
            property_value=cnpj,
        )

        return executor

    def solve_captcha_executor(
        self
    ) -> BaseExecutor:
        """
        Executor to solve the captcha.
        To execute an executor the method 'run()' must be called.
        """
        # Get captcha image element
        import time

        time.sleep(5)
        captcha_image_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.IMAGE_CAPTCHA_LOCATOR)
        )

        

        captcha_b64 = base64.b64encode(captcha_image_element.screenshot_as_png).decode("ascii")
        captcha_text = self.image_processor.get_text(
            ImageProcessorInput(base64_img=captcha_b64)
        ).text.strip()
        print(captcha_text)
        
        
        # Insert captcha text
        captcha_input_element = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located(locators.INPUT_CAPTCHA_LOCATOR)
        )
        time.sleep(1)
        #captcha_image_element.click()
        time.sleep(1)

        x_position = 500
        y_position = 100
        import pyautogui
        time.sleep(2)
        subprocess.call(["xdotool", "mousemove", str(x_position), str(y_position)])
        pyautogui.write(captcha_text)
        # self.driver.execute_script(
        #     ("""
        #         let input = arguments[0];
        #         let value = arguments[1];
        #         input.value = value;
        #         input.dispatchEvent(new Event('input', {bubbles: true}));
        #         input.dispatchEvent(new Event('change', {bubbles: true}));
        #     """),
        #     captcha_input_element,
        #     captcha_text,
        # )
        
        # action = InsertText(
        #     self.driver,
        #     captcha_input_element,
        #     captcha_text,
        # )

        # executor = RetryActionUntilElementHasAPropertyValue(
        #     action=action,
        #     web_element=captcha_input_element,
        #     property_name="value",
        #     property_value=captcha_text,
        # )

        

    def run(
        self,
        cnpj: str,
    ) -> None:
        """
        Run the consulta page.
        Args:
            cnpj: the CNPJ value as a str
        """
        import time
        self.redirect_to_page_executor().run()
        self.accept_cookies_executor().run()
        self.select_tipo_certidao()
        self.insert_cnpj_executor(cnpj).run()
        self.solve_captcha_executor()
        time.sleep(10000)

if __name__ == "__main__":
    from automacao_certificados.selenium_automations.infra.webdriver import get_stealth_webdriver
    driver = get_stealth_webdriver()
    consulta_page = ConsultaPage(driver)
    consulta_page.run("12345678901234")
