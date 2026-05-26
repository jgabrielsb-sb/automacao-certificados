"""
Botasaurus rewrite of ConsultaPage for São Paulo municipal certificate.

Botasaurus is built on nodriver (CDP), NOT on Selenium, so there is no
underlying Selenium WebDriver to fall back to. Everything that would
normally use Selenium's Select class, XPath finders, or screenshot_as_png
is handled here through driver.run_js() instead.
"""

import base64
import tempfile
import time
from pathlib import Path

from botasaurus.browser import browser, Driver, Wait
from botasaurus_driver import cdp

from automacao_certificados.selenium_automations.core.models.interfaces.dto_image_processor import ImageProcessorInput
from automacao_certificados.selenium_automations.core.interfaces import ImageProcessorPort
from automacao_certificados.selenium_automations.adapters.extractors import CertificadoSaoPauloExtractor
from automacao_certificados.selenium_automations.core.models import dto_document

URL = "https://duc.prefeitura.sp.gov.br/certidoes/forms_anonimo/frmConsultaEmissaoCertificado.aspx"

SHADOW_HOST_CSS = (
    "#ctl00_ConteudoPrincipal_consentimento_componenteConsentimento "
    "> div > prodamsp-componente-consentimento"
)
ACCEPT_COOKIES_CSS = (
    "#modalPanelAtencao > div:nth-child(2) > div "
    "> div:nth-child(2) > div > div > input:nth-of-type(1)"
)

EMITIR_BTN_CSS = "input[value*='Emitir']"

# Captcha image can be reached with a CSS selector (aria-label attribute)
CAPTCHA_IMG_CSS = "div[aria-label*='digo de imagem'] > div > img"

class DownloadPageException(Exception):
    pass

class DownloadPage:
    def __init__(
        self,
        driver: Driver,
        image_processor: ImageProcessorPort,
    ):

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
    
    def _setup_download_dir(self) -> Path:
        download_dir = Path(tempfile.mkdtemp(prefix="certidao_sp_"))
        self.driver.run_cdp_command(
            cdp.browser.set_download_behavior(
                behavior="allow",
                download_path=str(download_dir),
                events_enabled=True,
            )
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
        raise TimeoutError(f"PDF not downloaded to {download_dir} within {timeout}s")

    def solve_captcha(self) -> str:
        time.sleep(5)  # let the captcha image fully render its pixels

        captcha_b64 = self._get_captcha_b64()
        captcha_text = self.image_processor.get_text(
            ImageProcessorInput(base64_img=captcha_b64)
        ).text.strip()
        captcha_text = "".join(c for c in captcha_text if c.isalnum())[:5]
        print(f"Captcha solved: {captcha_text}")

        captcha_input = self.driver.wait_for_element(
            "div[aria-label*='digo de imagem'] > div > input",
            wait=Wait.SHORT,
        )
        captcha_input.click()
        captcha_input.type(captcha_text)

        time.sleep(3)

        self.driver.run_js("""
            var xpath = "//*[contains(text(), 'Informe o número do CNPJ')]/parent::div/child::input";
            var cnpjEl = document.evaluate(
                xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null
            ).singleNodeValue;
            var panel = document.querySelector('[id*="pnlControle"]');
            if (panel && cnpjEl) {
                panel.setAttribute('ctrlID', '1103861');
            }
        """)

        self.driver.run_js("""
            const btnEmitir = document.querySelector('[id*="btnEmitir"]');
            btnEmitir.focus();
            btnEmitir.dispatchEvent(new MouseEvent("mouseover", {
                bubbles: true, cancelable: true, view: window
            }));
        """)

        download_dir = self._setup_download_dir()

        emitir_btn = self.driver.wait_for_element("[id*='btnEmitir']", wait=Wait.LONG)
        emitir_btn.click()

    def get_pdf_b64(self) -> str:
        return self._wait_for_pdf(self.download_dir, timeout=30)

    def run(self, cnpj: str) -> tuple[dto_document.DocumentExtracted, str]:
        try:
            self.redirect_to_page()
            self.accept_cookies()
            self.select_tipo_certidao()
            self.insert_cnpj(cnpj)
        except Exception as e:
            raise DownloadPageException(
                f"Error while downloading the PDF: {e}"
                "The error is possibly on redirecting to the page,"
                "accepting cookies, selecting the type of certificateor inserting the CNPJ"
            )

        try:
            self.solve_captcha()
            base64_pdf = self.get_pdf_b64()
            document_extracted = CertificadoSaoPauloExtractor(base64_pdf=base64_pdf).run()
            return document_extracted, base64_pdf
        except Exception as e:
            raise DownloadPageException(
                f"Error while solving downloading the PDF: {e}"
                "The error is probably on solving the captcha."
            )

        
    


if __name__ == "__main__":
    from groq import Groq
    from automacao_certificados.config import settings
    from automacao_certificados.selenium_automations.adapters.image_processor.groq_image_processor import GroqImageProcessor
    image_processor = GroqImageProcessor(client=Groq(api_key=settings.groq_api_key))

    @browser(headless=False)
    def run_task(driver: Driver, data):
        page = ConsultaPageBotasaurus(driver=driver, image_processor=image_processor)
        pdf_b64 = page.run(cnpj=data["cnpj"])
        with open("certidao.pdf", "wb") as f:
            f.write(base64.b64decode(pdf_b64))
        return pdf_b64
        
    print(run_task({"cnpj": "395.490.750/001-61"}))

        

   
