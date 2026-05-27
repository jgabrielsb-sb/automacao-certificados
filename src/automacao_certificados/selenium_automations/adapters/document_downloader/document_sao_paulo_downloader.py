from automacao_certificados.selenium_automations.core.interfaces import DocumentDownloaderPort
from automacao_certificados.selenium_automations.core.models import *
from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_sao_paulo import DownloadPage
from automacao_certificados.selenium_automations.core.exceptions import DocumentExtractorException

class DocumentSaoPauloDownloaderException(Exception):
    pass


class DocumentSaoPauloDownloader(DocumentDownloaderPort):
    def __init__(
        self,
        download_page: DownloadPage,
        max_attempts: int = 5,
    ):
        """
        The document São Paulo downloader is an implementation of the document downloader port
        that uses a consulta page to download the municipal certificate for São Paulo.
        """
        if not isinstance(download_page, DownloadPage):
            raise ValueError("consulta_page must be a ConsultaPage")

        self.download_page = download_page
        self.max_attempts = max_attempts

    def get_document(self, input: DocumentDownloaderInput) -> DocumentDownloaderOutput:
        """
        Downloads the document by running the consulta page.

        :param input: The input of the document downloader.
        :type input: DocumentDownloaderInput
        :return: The document downloader output.
        :rtype: DocumentDownloaderOutput
        """
        if not isinstance(input, DocumentDownloaderInput):
            raise ValueError("input must be a DocumentDownloaderInput")
 
        errors : list[str] = []

        for _ in range(self.max_attempts):
            try:
                document_extracted, base64_pdf = self.download_page.run(cnpj=input.cnpj)
                return DocumentDownloaderOutput(
                    document_extracted=document_extracted,
                    base64_pdf=base64_pdf
                )
            except DocumentExtractorException as e:
                errors.append(str(e))
                break
            except Exception as e:
                errors.append(str(e))
                continue
                     
        raise DocumentSaoPauloDownloaderException(
            f"Failed to download the document after {self.max_attempts} attempts. Errors: {errors}"
        )