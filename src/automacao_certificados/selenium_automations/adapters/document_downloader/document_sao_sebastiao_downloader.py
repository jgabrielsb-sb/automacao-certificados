from automacao_certificados.selenium_automations.core.interfaces import DocumentDownloaderPort
from automacao_certificados.selenium_automations.core.models import *
from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_sao_sebastiao.pages import (
    DownloadPage,
)


class DocumentSaoSebastiaoDownloader(DocumentDownloaderPort):
    def __init__(self, download_page: DownloadPage):
        if not isinstance(download_page, DownloadPage):
            raise ValueError("download_page must be a DownloadPage")

        self.download_page = download_page

    def get_document(self, input: DocumentDownloaderInput) -> DocumentDownloaderOutput:
        if not isinstance(input, DocumentDownloaderInput):
            raise ValueError("input must be a DocumentDownloaderInput")

        document_extracted, base64_pdf = self.download_page.run(cnpj=input.cnpj)
        return DocumentDownloaderOutput(
            document_extracted=document_extracted,
            base64_pdf=base64_pdf,
        )
