from seleniumbase import Driver
import time
import subprocess


class StealthChromeWebdriver:
    def __init__(
        self,
        window_position: tuple[int, int] = (0,0),
        window_size: tuple[int, int] = (1280, 900),
        uc: bool = True,
        #certificate_path: str = None
    ):
        if not isinstance(window_position, tuple):
            raise TypeError("window_position must be a tuple")
        if not isinstance(window_size, tuple):
            raise TypeError("window_size must be a tuple")
        if not isinstance(uc, bool):
            raise TypeError("uc must be a boolean")
        

        self.window_position = window_position
        self.window_size = window_size
        self.uc = uc
        #self.certificate_path = certificate_path

    def install_certificate(self):
        #TODO: Implement certificate installation
        pass

    def get_webdriver(self):
        driver = Driver(browser="chrome", uc=self.uc)
        #driver.set_window_position(self.window_position[0], self.window_position[1])
        #driver.set_window_size(self.window_size[0], self.window_size[1])
        return driver

def get_stealth_webdriver():
    return StealthChromeWebdriver().get_webdriver()


