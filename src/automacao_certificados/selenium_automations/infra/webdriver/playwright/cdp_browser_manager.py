"""Browser manager that launches real Chrome and connects via CDP (async Playwright)."""

import asyncio
import shutil
import subprocess
import zipfile
from pathlib import Path

from playwright.async_api import Page, async_playwright

try:
    from playwright_stealth import Stealth
except ImportError:
    Stealth = None

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

_CDP_PORT = 9222

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
_PROFILE_ZIP = _PROJECT_ROOT / "chrome_profile.zip"
_PROFILE_DIR = _PROJECT_ROOT / "_chrome_profile"
_MARKER = _PROFILE_DIR / ".extracted_at"

_stealth = (
    Stealth(
        navigator_platform_override="Linux x86_64",
        navigator_languages_override=("pt-BR", "pt"),
    )
    if Stealth
    else None
)

CHROME_PROFILE_DIR = Path('/home/jgabrielsb/Documents/Default') # Set your own chrome profile directory here

def _ensure_profile() -> Path:
    # """Ensure Chrome profile is extracted and return the user_data_dir path."""
    # if not _PROFILE_ZIP.exists():
    #     raise FileNotFoundError(
    #         f"Chrome profile zip not found: {_PROFILE_ZIP}\n"
    #         "Copy chrome_profile.zip to the project root."
    #     )

    # zip_mtime = _PROFILE_ZIP.stat().st_mtime

    # if _MARKER.exists():
    #     marker_mtime = float(_MARKER.read_text().strip())
    #     if marker_mtime >= zip_mtime:
    #         return _PROFILE_DIR

    # if _PROFILE_DIR.exists():
    #     shutil.rmtree(_PROFILE_DIR)

    # _PROFILE_DIR.mkdir()
    # with zipfile.ZipFile(_PROFILE_ZIP, "r") as zf:
    #     zf.extractall(_PROFILE_DIR)

    # _MARKER.write_text(str(zip_mtime))
    # return _PROFILE_DIR
    return CHROME_PROFILE_DIR


def _find_chrome() -> str:
    """Find the Google Chrome executable on the system."""
    for name in ("google-chrome", "google-chrome-stable"):
        path = shutil.which(name)
        if path:
            return path
    raise FileNotFoundError("Google Chrome not found on the system")


class CdpBrowserManager:
    """Launches real Chrome and connects via CDP using async Playwright."""

    def __init__(self, headless: bool = False) -> None:
        self.headless = headless
        self._playwright = None
        self._browser = None
        self._process = None
        self.context = None
        self.page: Page | None = None

    async def __aenter__(self) -> "CdpBrowserManager":
        user_data_dir = _ensure_profile()
        chrome_path = _find_chrome()

        args = [
            chrome_path,
            f"--remote-debugging-port={_CDP_PORT}",
            f"--user-data-dir={user_data_dir}",
        ]
        if self.headless:
            args.append("--headless=new")

        self._process = subprocess.Popen(
            args,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        await asyncio.sleep(2)

        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.connect_over_cdp(
            f"http://localhost:{_CDP_PORT}"
        )
        self.context = self._browser.contexts[0]
        self.page = await self.context.new_page()

        if _stealth:
            await _stealth.apply_stealth_async(self.page)

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._browser:
            try:
                await self._browser.close()
            except Exception:
                pass
        if self._playwright:
            try:
                await self._playwright.stop()
            except Exception:
                pass
        if self._process:
            self._process.terminate()
            try:
                self._process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._process.kill()

if __name__ == "__main__":
    async def main():
        async with CdpBrowserManager() as browser:
            await browser.page.goto("https://www.google.com")
            await browser.page.screenshot(path="screenshot.png")

    asyncio.run(main())

