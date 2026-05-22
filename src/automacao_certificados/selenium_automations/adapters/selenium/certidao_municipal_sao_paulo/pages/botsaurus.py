"""
Botasaurus rewrite of ConsultaPage for São Paulo municipal certificate.

Botasaurus is built on nodriver (CDP), NOT on Selenium, so there is no
underlying Selenium WebDriver to fall back to. Everything that would
normally use Selenium's Select class, XPath finders, or screenshot_as_png
is handled here through driver.run_js() instead.
"""

import time

from botasaurus.browser import browser, Driver, Wait

from automacao_certificados.selenium_automations.core.models.interfaces.dto_image_processor import ImageProcessorInput
from automacao_certificados.selenium_automations.core.interfaces import ImageProcessorPort

URL = "https://duc.prefeitura.sp.gov.br/certidoes/forms_anonimo/frmConsultaEmissaoCertificado.aspx"

SHADOW_HOST_CSS = (
    "#ctl00_ConteudoPrincipal_consentimento_componenteConsentimento "
    "> div > prodamsp-componente-consentimento"
)
ACCEPT_COOKIES_CSS = (
    "#modalPanelAtencao > div:nth-child(2) > div "
    "> div:nth-child(2) > div > div > input:nth-of-type(1)"
)

# Captcha image can be reached with a CSS selector (aria-label attribute)
CAPTCHA_IMG_CSS = "div[aria-label*='digo de imagem'] > div > img"


class ConsultaPageBotasaurus:
    def __init__(self, driver: Driver, image_processor: ImageProcessorPort):
        self.driver = driver
        self.image_processor = image_processor

    def redirect_to_page(self) -> None:
        self.driver.get(URL)
        # Wait until the main form container is present
        self.driver.wait_for_element(
            "#ctl00_ConteudoPrincipal_consentimento_componenteConsentimento",
            wait=Wait.LONG,
        )

    def accept_cookies(self) -> None:
        shadow_host = self.driver.wait_for_element(SHADOW_HOST_CSS, wait=Wait.LONG)
        shadow_root = shadow_host.get_shadow_root()
        accept_btn = shadow_root.select(ACCEPT_COOKIES_CSS, wait=Wait.SHORT)
        accept_btn.click()

    def select_tipo_certidao(self) -> None:
        time.sleep(3)
        # Botasaurus has no Select-by-visible-text; use JS with document.evaluate
        self.driver.run_js("""
            var xpath = "//*[contains(text(), 'Tipo de Certidão')]/parent::div/child::select";
            var sel = document.evaluate(
                xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null
            ).singleNodeValue;
            for (var i = 0; i < sel.options.length; i++) {
                if (sel.options[i].text.indexOf('Certidão Tributária Mobiliária') !== -1) {
                    sel.value = sel.options[i].value;
                    sel.dispatchEvent(new Event('change', {bubbles: true}));
                    break;
                }
            }
        """)

    def insert_cnpj(self, cnpj: str) -> None:
        time.sleep(3)
        # Botasaurus passes the second arg as `args` inside the script
        self.driver.run_js("""
            var xpath = "//*[contains(text(), 'Informe o número do CNPJ')]/parent::div/child::input";
            var el = document.evaluate(
                xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null
            ).singleNodeValue;
            el.value = args;
            el.dispatchEvent(new Event('input', {bubbles: true}));
            el.dispatchEvent(new Event('change', {bubbles: true}));
        """, cnpj)

    def _get_captcha_b64(self) -> str:
        # Render the img to a canvas and return its base64 PNG data.
        # This is synchronous because the image is already loaded by the time we call it.
        return self.driver.run_js("""
            var xpath = "//div[contains(@aria-label, 'digo de imagem')]/div/img";
            var img = document.evaluate(
                xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null
            ).singleNodeValue;
            var canvas = document.createElement('canvas');
            canvas.width  = img.naturalWidth  || img.width;
            canvas.height = img.naturalHeight || img.height;
            canvas.getContext('2d').drawImage(img, 0, 0);
            return canvas.toDataURL('image/png').split(',')[1];
        """)

    def solve_captcha(self) -> None:
        time.sleep(5)  # let the captcha image fully render its pixels

        captcha_b64 = self._get_captcha_b64()
        captcha_text = self.image_processor.get_text(
            ImageProcessorInput(base64_img=captcha_b64)
        ).text.strip()
        captcha_text = "".join(c for c in captcha_text if c.isalnum())[:5]
        print(f"Captcha solved: {captcha_text}")

        # Navigate from the captcha image container to the nearby text input,
        # avoiding XPath text-matching which breaks on accented characters.
        self.driver.run_js("""
            var img = document.querySelector("div[aria-label*='digo de imagem'] > div > img");
            var container = img.closest("div[aria-label]");
            var el = container.parentElement.querySelector("input[type='text'], input:not([type])");
            el.value = args;
            el.dispatchEvent(new Event('input', {bubbles: true}));
            el.dispatchEvent(new Event('change', {bubbles: true}));
        """, captcha_text)

        self.driver.run_js("""
            var btn = document.evaluate(
                "//input[contains(@value, 'Emitir')]", document, null,
                XPathResult.FIRST_ORDERED_NODE_TYPE, null
            ).singleNodeValue;
            btn.click();
        """)

    def run(self, cnpj: str) -> None:
        self.redirect_to_page()
        self.accept_cookies()
        self.select_tipo_certidao()
        self.insert_cnpj(cnpj)
        self.solve_captcha()
        time.sleep(100)


if __name__ == "__main__":
    from groq import Groq
    from automacao_certificados.config import settings
    from automacao_certificados.selenium_automations.adapters.image_processor.groq_image_processor import GroqImageProcessor

    image_processor = GroqImageProcessor(client=Groq(api_key=settings.groq_api_key))

    @browser(headless=False)
    def run_task(driver: Driver, data):
        page = ConsultaPageBotasaurus(driver=driver, image_processor=image_processor)
        page.run(cnpj=data["cnpj"])

    run_task({"cnpj": "395.490.750/001-61"})
