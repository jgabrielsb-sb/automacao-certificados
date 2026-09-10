from automacao_certificados.selenium_automations.application.workflow.factories.base_workflow_factory import WorkflowFactory

from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_sao_paulo.pages import *
from automacao_certificados.selenium_automations.application.workflow.workflow import Workflow
from automacao_certificados.selenium_automations.adapters import *
from automacao_certificados.selenium_automations.infra.api_requester import (
    CertificadoAPIRequester,
    PPEAPIRequester,
)

from automacao_certificados.config import settings

from botasaurus.browser import browser, Driver
from openai import OpenAI


class _SaoPauloWorkflowRunner:
    """Wraps Workflow execution inside a @browser session managed by botasaurus."""

    def __init__(self, image_processor, certificado_api_persistance, ppe_api_persistance):
        self._image_processor = image_processor
        self._certificado_api_persistance = certificado_api_persistance
        self._ppe_api_persistance = ppe_api_persistance

    def run(self, cnpj: str):
        ip = self._image_processor
        cap = self._certificado_api_persistance
        pap = self._ppe_api_persistance
        _result = [None]

        @browser(headless=True)
        def _task(driver: Driver, data: str):
            document_downloader = DocumentSaoPauloDownloader(
                download_page=DownloadPage(driver=driver, image_processor=ip)
            )
            _result[0] = Workflow(
                document_downloader=document_downloader,
                certificado_api_persistance=cap,
                ppe_api_persistance=pap,
            ).run(cnpj=data)

        _task(cnpj)
        return _result[0]


class SaoPauloWorkflowFactory(WorkflowFactory):
    def get_workflow(self) -> _SaoPauloWorkflowRunner:
        http_client = HttpxClient()

        image_processor = OpenRouterImageProcessor(
            client=OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=settings.openrouter_api_key,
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

        return _SaoPauloWorkflowRunner(
            image_processor=image_processor,
            certificado_api_persistance=certificado_api_persistance,
            ppe_api_persistance=ppe_api_persistance,
        )


if __name__ == "__main__":
    workflow = SaoPauloWorkflowFactory().get_workflow()
    workflow.run(cnpj="39549075000161")
