from selenium.webdriver.common.by import By


class Locators:
    URL = "https://saosebastiao.iibr.com.br/pub/pub_dashboard.php"
    DESIRED_PAGE_TITLE = "Área do Cidadão"

    BTN_CERTIDAO_NEGATIVA_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Certidão Negativa de Débitos')]/parent::div/span",
    )

    INPUT_CNPJ_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'CPF/CNPJ*')]/parent::div/input",
    )

    SELECT_FINALIDADE_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Finalidade*')]/parent::div/select",
    )

    BTN_EMITIR_CERTIDAO_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Emitir Certidão')]",
    )

    ERROR_CNPJ_NAO_ENCONTRADO_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Cadastro do CPF/CNPJ')]",
    )

    ERROR_CERTIDAO_NAO_DISPONIVEL_LOCATOR = (
        By.XPATH,
        "//*[contains(normalize-space(.), 'Certidão não disponível')]",
    )


locators = Locators()
