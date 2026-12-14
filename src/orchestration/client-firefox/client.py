import os

from fastapi import FastAPI
from selenium import webdriver

PCAP_DIR = "/data/captures"


def start_firefox() -> webdriver.Firefox:
    # options from https://github.com/bcebere/Understanding-and-Explaining-Web-Fingerprinting-with-a-Protocol-Centric-Approach/blob/main/crawlers/src/tls_crawler/crawl.py
    # eliminate background noise which would poison our traffic captures
    options = webdriver.FirefoxOptions()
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

    # disable ipv6 for proper wireguard routing
    options.set_preference("network.dns.disableIPv6", True)
    firefox_browser = webdriver.Firefox(options)
    firefox_browser.set_page_load_timeout(60)
    firefox_browser.delete_all_cookies()
    return firefox_browser


app = FastAPI()


@app.get("/load_website/")
async def load_website_firefox(website: str, run: str, keylogfile: str):
    os.makedirs(os.path.join(PCAP_DIR, run, ""), exist_ok=True)
    os.environ["SSLKEYLOGFILE"] = os.path.join(PCAP_DIR, run, keylogfile)
    firefox_browser = start_firefox()

    print(f"Loading URL", website)
    try:
        firefox_browser.get(website)
    except Exception as e:
        print("Failed loading URL", website, e)
        return {"success": False, "error": str(e)}
    else:
        print("Loaded URL", website)
        return {"success": True}
    finally:
        firefox_browser.quit()
