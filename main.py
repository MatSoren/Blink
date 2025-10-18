from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import json
import time


def fetchUserPosts(username: str, driver: webdriver.Chrome) -> list[str]:
    driver.get(f"https://www.instagram.com/{username}/")
    wait = WebDriverWait(driver, 10)

    def get_post_list():
        href_list = map(
            lambda a: a.get_dom_attribute("href"),
            driver.find_elements(By.TAG_NAME, "a"),
        )

        def filtering_valid_posts(a: WebElement) -> bool:
            if a is None:
                return False
            if a.get_attribute("href") is None:
                return False
            if (
                a.get_dom_attribute("href").count(f"/{username}/p/") > 0
                or a.get_dom_attribute("href").count(f"/{username}/reel/") > 0
            ):
                return True
            return False

        return list(
            filter(
                filtering_valid_posts,
                driver.find_elements(By.TAG_NAME, "a"),
            )
        )

    posts = []

    now = time.time()
    max_wait_time = 10
    while len(posts) == 0 and (time.time() - now) < max_wait_time:
        posts = get_post_list()

    return list(map(lambda a: a.get_dom_attribute("href"), posts))

def getUserData(userId):
    with open("data.json") as f:
        data = json.load(f)

    data_list = data.get(userId, None)
    return data_list

def web_element_has_attribute(
        web_element: WebElement, attr_name: str, attr_value: str | int
    ) -> bool:
        attr = None
        try:
            print("into web_element_has_attribute")
            attr = web_element.get_attribute(attr_name)
        except:
            print("except")
            return False
        if attr is None:
            return False

        if attr != attr_value:
            return False
        return True


def configure_driver() -> webdriver.Chrome:
    opts = Options()
    opts.add_argument("--no-sandbox")
    # opts.add_argument("--headless=new")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--user-data-dir=./chrome-blink-profile")
    service = Service("/usr/bin/chromedriver")

    return webdriver.Chrome(service=service, options=opts)


def __main__():
    driver = configure_driver()

    userData = getUserData("moty")
    userData = userData["subscriptions"]["instagram"]
    
    for data in userData:        
        posts = fetchUserPosts(data, driver)
        print(posts)

    a = input("Press Enter to close the browser...")
    driver.quit()


if __name__ == "__main__":
    __main__()
