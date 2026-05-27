from pathlib import Path
from botasaurus.browser import browser
from botasaurus_driver import Driver


DOWNLOAD_DIR = Path("/home/jgabrielsb/Documents/Programming/Sebrae/automacao-certificados/downloads").resolve()
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def create_custom_driver(data):
    driver = Driver()

    # If your Botasaurus driver exposes CDP commands, configure download behavior here.
    # The exact method name may vary by version.
    driver.run_cdp_command(
        "Network.enable",
    )

    return driver

def get_stealth_webdriver():
    return create_custom_driver()