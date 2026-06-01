from selenium.webdriver.common.by import By


class Locators:
    IFRAME_LOCATOR = (
        By.XPATH,
        "//iframe"
    )

    INPUT_CNPJ_LOCATOR = (
        By.XPATH,
        "//input[@name='txtCNPJ']"
    )

    SELECT_TIPO_CERTIDAO_LOCATOR = (
        By.XPATH,
        "//*[contains(text(), 'Tipo de Certidão')]/parent::div/child::select"
    )

    IMAGE_CAPTCHA_LOCATOR = (
        By.XPATH,
        "//img"
    )

    INPUT_CAPTCHA_LOCATOR = (
        By.XPATH,
        "/html/body/div[5]/table/tbody/tr/td[2]/input"
    )
    

    BTN_CONSULTAR_LOCATOR = (
        By.XPATH,
        " /html/body/p/input[1]"
    )

    ERROR_MESSAGE_LOCATOR = (
        By.ID,
        "msgErro"
    )

    # TEXT_WRONG_CAPTCHA_LOCATOR = (
    #     By.XPATH,
    #     "//*[contains(text(), 'código errado')]"
    # )

    CERTIFICADO_TABLE_LOCATOR = (
        By.XPATH,
        '//form[@name="frmFPC"]'
    )


locators = Locators()
