from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import requests

# ================== INPUT ==================
COURSE_NUMBER = input("Enter course number: ").strip()
SECTION_NUMBER = input("Enter section number: ").strip()

USERNAME = "2300906046"
PASSWORD = "Jkrr6326"

WEBHOOK_URL = "https://discord.com/api/webhooks/1317544093680664607/O4sN9G1Ej4ZPwRk5H-xf6lMz__V5VHZ7F-4K5Wk7KKKnEqrav31MG3VALHemYcFKrckn"
# ===========================================

# Launch browser
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
wait = WebDriverWait(driver, 10)

# Login
driver.get("https://student.aabu.edu.jo/nreg//RegPeriodInfo.jsp")
wait.until(EC.presence_of_element_located((By.NAME, "UsrId"))).send_keys(USERNAME)
driver.find_element(By.NAME, "password").send_keys(PASSWORD + Keys.RETURN)

time.sleep(3)
driver.get("https://student.aabu.edu.jo/nreg/Reg/index.jsp")
time.sleep(3)


def check_section_status():
    try:
        search = wait.until(EC.presence_of_element_located((By.NAME, "mat_number")))
        search.clear()
        search.send_keys(COURSE_NUMBER)
        time.sleep(1)

        driver.find_element(By.XPATH, '//input[@value="بحـــث"]').click()
        time.sleep(2)

        rows = driver.find_elements(By.CSS_SELECTOR, "#REDANDBLACK tbody tr")

        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")
            if len(cells) < 11:
                continue

            section_id = cells[2].text.strip().replace(" ", "")

            if section_id == SECTION_NUMBER:
                row_text = row.text

                name = cells[1].text.strip()
                time_from = cells[4].text.strip()
                time_to = cells[5].text.strip()
                rate = cells[-1].text.strip()

                is_open = "مغلقة" not in row_text

                return {
                    "open": is_open,
                    "name": name,
                    "from": time_from,
                    "to": time_to,
                    "rate": rate,
                    "raw": row_text
                }

        return None

    except Exception as e:
        print("⚠️ Error during checking:", e)
        return None


def send_discord(info):
    content = (
        f"🚨 Section is open!\n"
        f"Course Name: {info['name']}\n"
        f"Course Number: {COURSE_NUMBER}\n"
        f"Section Number: {SECTION_NUMBER}\n"
        f"Time: {info['from']} - {info['to']}\n"
        f"Rate: {info['rate']}"
    )
    data = {"content": content}
    try:
        response = requests.post(WEBHOOK_URL, json=data)
        if response.status_code == 204:
            print("📧 Discord notification sent successfully")
        else:
            print("⚠️ Error sending Discord notification:", response.status_code)
    except Exception as e:
        print("⚠️ Error while sending Discord:", e)


# ===================== Continuous Monitoring =====================
print("🔄 Monitoring section...")

while True:
    info = check_section_status()

    if info is None:
        print("⚠️ Section number not found, retrying in 30 seconds")
    else:
        if info["open"]:
            send_discord(info)
            print("🎉 Section is now open!")
            break
        else:
            print("❌ Section is closed, retrying in 30 seconds")

    time.sleep(30)
