import time
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium_package.executors import *
from selenium_package.interfaces import *
from selenium_package.actions import *

from automacao_certificados.selenium_automations.core.interfaces import *
from automacao_certificados.selenium_automations.utils.utils import html_to_base64_pdf
from automacao_certificados.selenium_automations.adapters.extractors import CertificadoPalmeiraDosIndiosExtractor
from ..locators import locators


class DownloadPage(DownloadPagePort):
    def __init__(
        self,
        driver: WebDriver,
    ):
        self.driver = driver

    def go_to_download_page_executor(
        self,
    ) -> BaseExecutor:
        desired_tab_title = "agilicloud"
        desired_url = "EmitirRelatorio"

        action = GoToTabThatContainsTitle(
            self.driver,
            desired_tab_title=desired_tab_title
        )
        executor = RetryActionUntilUrlContains(
            action=action,
            desired_url=desired_url
        )

        return executor

    def get_certificado_base64_pdf_executor(
        self,
    ) -> BaseExecutor:
        report_panel = WebDriverWait(self.driver, 5).until(
            EC.presence_of_element_located(locators.CERTIFICADO_IMAGE_LOCATOR)
        )

        extract_html_script = """
        var styleTags = document.querySelectorAll('style');
        var stylesContent = '';
        for (var i = 0; i < styleTags.length; i++) {
            stylesContent += styleTags[i].outerHTML + '\\n';
        }

        var reportPanel = arguments[0];
        var reportContent = reportPanel.innerHTML;

        return {
            styles: stylesContent,
            content: reportContent
        };
        """

        result = self.driver.execute_script(extract_html_script, report_panel)
        styles_html = result['styles']
        report_content_html = result['content']

        calculate_dimensions_script = """
        var reportPanel = arguments[0];
        var rect = reportPanel.getBoundingClientRect();
        var height = rect.height || reportPanel.scrollHeight || reportPanel.offsetHeight;
        var width = rect.width || reportPanel.scrollWidth || reportPanel.offsetWidth;

        var maxHeight = 1100;
        var maxWidth = 794;

        var scaleX = 1;
        var scaleY = 1;

        if (width > maxWidth) {
            scaleX = maxWidth / width;
        }
        if (height > maxHeight) {
            scaleY = maxHeight / height;
        }

        var scale = Math.min(scaleX, scaleY, 1);

        return {
            height: height,
            width: width,
            scale: scale
        };
        """

        dimensions = self.driver.execute_script(calculate_dimensions_script, report_panel)
        content_scale = dimensions['scale']

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    {styles_html}
    <style>
        @page {{
            margin: 0;
            size: A4;
            overflow: hidden;
        }}
        html, body {{
            margin: 0;
            padding: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
        }}
        body {{
            display: flex;
            align-items: flex-start;
            justify-content: flex-start;
        }}
        #certificate-container {{
            width: 100%;
            transform-origin: top left;
            transform: scale({content_scale});
            page-break-inside: avoid !important;
            break-inside: avoid !important;
        }}
        * {{
            page-break-inside: avoid !important;
            break-inside: avoid !important;
            page-break-after: avoid !important;
            break-after: avoid !important;
            page-break-before: avoid !important;
            break-before: avoid !important;
        }}
        table {{
            page-break-inside: avoid !important;
            break-inside: avoid !important;
            width: 100%;
            border-collapse: collapse;
        }}
        tr {{
            page-break-inside: avoid !important;
            break-inside: avoid !important;
        }}
        td, th {{
            page-break-inside: avoid !important;
            break-inside: avoid !important;
        }}
        div, p, span, h1, h2, h3, h4, h5, h6 {{
            page-break-inside: avoid !important;
            break-inside: avoid !important;
        }}
    </style>
</head>
<body>
    <div id="certificate-container">
        {report_content_html}
    </div>
</body>
</html>"""

        return html_to_base64_pdf(html=html)

    def run(
        self,
    ) -> None:
        self.go_to_download_page_executor().run()
        pdf = self.get_certificado_base64_pdf_executor()
        document_extracted = CertificadoPalmeiraDosIndiosExtractor(driver=self.driver).run()
        return document_extracted, pdf
