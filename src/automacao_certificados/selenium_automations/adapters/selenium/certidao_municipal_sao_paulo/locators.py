from selenium.webdriver.common.by import By


class Locators:
    SHADOW_ROOT_LOCATOR = (
        By.XPATH,
        "//*[@id='ctl00_ConteudoPrincipal_consentimento_componenteConsentimento']/div/prodamsp-componente-consentimento"
    )

    ACCEPT_COOKIES_LOCATOR = (
       By.CSS_SELECTOR,
      "#modalPanelAtencao > div:nth-child(2) > div > div:nth-child(2) > div > div > input:nth-of-type(1)"
    )

    SELECT_TIPO_CERTIDAO_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Tipo de Certidão')]/parent::div/child::select"
    )

    INPUT_CNPJ_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Informe o número do CNPJ')]/parent::div/child::input"
    )

    IMAGE_CAPTCHA_LOCATOR = (
        By.XPATH,
        "//div[contains(@aria-label, 'código de imagem')]/div/img"
    )

    INPUT_CAPTCHA_LOCATOR = (
        By.XPATH,
        "//div[contains(@aria-label, 'código de imagem')]/div/input"
    )

locators = Locators()
