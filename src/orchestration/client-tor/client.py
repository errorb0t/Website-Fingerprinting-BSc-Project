import os

from fastapi import FastAPI
from selenium.webdriver.firefox.options import Options
from tbselenium.tbdriver import TorBrowserDriver
from tbselenium.utils import start_xvfb, stop_xvfb

TBB_PATH = "/tor-browser"
PCAP_DIR = "/data/captures"


def start_tor() -> TorBrowserDriver:
    options = Options()
    options.add_argument("-headless")
    options.set_preference("security.mixed_content.use_hstsc", False)
    options.set_preference("network.stricttransportsecurity.preloadlist", False)
    options.set_preference("extensions.getAddons.cache.enabled", False)
    options.set_preference("browser.cache.disk.enable", False)
    options.set_preference("browser.cache.memory.enable", False)
    options.set_preference("browser.cache.offline.enable", False)
    options.set_preference("network.http.use-cache", False)
    options.set_preference("browser.startup.homepage_override.mstone", "ignore")
    options.set_preference("browser.search.geoip.url", "")
    options.set_preference("network.http.speculative-parallel-limit", 0)
    options.set_preference("network.dns.disablePrefetch", True)
    options.set_preference("network.prefetch-next", False)
    options.set_preference("OCSP.enabled", False)
    options.set_preference("security.ssl.enable_ocsp_stapling", False)
    options.set_preference("app.normandy.enabled", False)
    options.set_preference("browser.safebrowsing.downloads.remote.enabled", False)
    options.set_preference("extensions.blocklist.enabled", False)
    options.set_preference("network.captive-portal-service.enabled", False)
    options.set_preference("browser.aboutHomeSnippets.updateUrl", "")
    options.set_preference("network.dns.disableIPv6", True)

    tor_browser = TorBrowserDriver(TBB_PATH, headless=True, options=options)
    tor_browser.set_page_load_timeout(60)
    tor_browser.delete_all_cookies()
    return tor_browser


app = FastAPI()


@app.get("/load_website/")
async def load_website_tor(website: str, run: str, keylogfile: str):
    os.makedirs(os.path.join(PCAP_DIR, run, ""), exist_ok=True)
    os.environ["SSLKEYLOGFILE"] = os.path.join(PCAP_DIR, run, keylogfile)
    xvfb_display = start_xvfb()
    tor_browser = start_tor()

    print(f"Loading URL", website)
    try:
        tor_browser.load_url(website, wait_for_page_body=True)
    except Exception as e:
        print("Failed loading URL", website, e)
        return {"success": False, "error": str(e)}
    else:
        print("Loaded URL", website)
        return {"success": True}
    finally:
        tor_browser.quit()
        stop_xvfb(xvfb_display)
