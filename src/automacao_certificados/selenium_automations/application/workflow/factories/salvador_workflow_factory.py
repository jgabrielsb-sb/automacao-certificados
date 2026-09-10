from .base_workflow_factory import WorkflowFactory

from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_salvador.pages import *
from automacao_certificados.selenium_automations.application.workflow.workflow import Workflow
from automacao_certificados.selenium_automations.infra.webdriver import get_global_webdriver
from automacao_certificados.selenium_automations.adapters import *
from automacao_certificados.selenium_automations.adapters.image_processor.openrouter_single_letter_image_processor import OpenRouterSingleLetterImageProcessor
from automacao_certificados.selenium_automations.infra.api_requester import (
    CertificadoAPIRequester,
    PPEAPIRequester,
)

from automacao_certificados.config import settings

from openai import OpenAI


class SalvadorWorkflowFactory(WorkflowFactory):
    def get_workflow(self) -> Workflow:
        driver = get_global_webdriver()
        http_client = HttpxClient()

        image_processor = OpenRouterSingleLetterImageProcessor(
            client=OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=settings.openrouter_api_key,
            ),
        )

        document_downloader = DocumentSalvadorDownloader(
            consulta_page=ConsultaPage(
                driver=driver,
                image_processor=image_processor,
            ),
            download_page=DownloadPage(
                driver=driver,
            ),
        )
        certificado_api_persistance = CertificadoApiPersistance(
            api_requester=CertificadoAPIRequester(
                base_url=settings.base_certificado_api_url,
                http=http_client,
            )
        )
        ppe_api_persistance = PPEPersistance(
            api_requester=PPEAPIRequester(
                http=http_client,
                api_key=settings.ppe_api_key,
                base_url=settings.base_ppe_api_url,
            )
        )

        return Workflow(
            document_downloader=document_downloader,
            certificado_api_persistance=certificado_api_persistance,
            ppe_api_persistance=ppe_api_persistance,
        )
