
from automacao_certificados.selenium_automations.infra.webdriver import get_stealth_webdriver
from automacao_certificados.selenium_automations.composition.container import Container
from automacao_certificados.config import settings
from automacao_certificados.selenium_automations.adapters.image_processor.groq_image_processor import GroqImageProcessor
from automacao_certificados.selenium_automations.adapters.document_downloader import DocumentSaoPauloDownloader
container = Container()

document_downloader = DocumentSaoPauloDownloader(
    download_page=DownloadPage(
        driver=get_stealth_webdriver(),
    )
)