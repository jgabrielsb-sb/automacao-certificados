from selenium.webdriver.common.by import By


class Locators:
    URL = 'https://servicos-atalaia.prefeitura.info/pages/forms/certidao_negativa.php'

    CONTRIBUINTE_RADIO_LOCATOR = (
        By.XPATH,
        "//label[@id='imovelLabel']/parent::div/label"
    )

    CONTRIBUINTE_RADIO_INPUT_LOCATOR = (
        By.XPATH,
        "//label[@id='imovelLabel']/parent::div/label/input"
    )

    CNPJ_INPUT_LOCATOR = (
        By.XPATH,
        "//input[@placeholder='Cpf/Cnpj']"
    )

    BTN_GERAR_CERTIDAO_LOCATOR = (
        By.XPATH,
        "//button[contains(text(), 'Gerar Nova Certidão')]"
    )

    BTN_CONFIRMAR_LOCATOR = (
        By.XPATH,
        "//button[contains(text(), 'Confirmar')]"
    )
    DIV_ALERTA_LOCATOR = (
        By.XPATH,
        "//div[@id='alrt']"
    )
    ERROR_CPF_CNPJ_INVALIDO_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Cpf/Cnpj Invalido!')]"
    )

    ERROR_CONTRIBUINTE_NAO_ENCONTRADO_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Imóvel ou Contribuinte não encontrado')]"
    )

    CERTIDAO_TABLE_LOCATOR = (
        By.XPATH,
        "//table[@width='800']"
    )


locators = Locators()
