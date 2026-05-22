from automacao_certificados.selenium_automations.adapters.selenium.certidao_municipal_sao_paulo.pages.consulta_page import ConsultaPage
from automacao_certificados.selenium_automations.infra.webdriver import get_stealth_webdriver
from automacao_certificados.selenium_automations.composition.container import Container

from groq import Groq
from automacao_certificados.config import settings
from automacao_certificados.selenium_automations.adapters.image_processor.groq_image_processor import GroqImageProcessor

container = Container()

api_requester = container.adapter_factory.create_receita_api_requester()

consulta_page = ConsultaPage(
    driver=get_stealth_webdriver(),
    image_processor=GroqImageProcessor(
        client=Groq(api_key=settings.groq_api_key),
    )
)

consulta_page.run(cnpj='395.490.750/001-61')