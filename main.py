import time
import driver as d
import utils
import list
import time
from datetime import datetime

def main(profile):
    # Set chrome driver and open whatsapp
    driver = d.set(profile)
    driver.get("https://web.whatsapp.com")

    # Search for fibra contacts as soon as the whatsapp web is loaded
    success = False
    while not success:
        try:
            utils.search("fibra", driver)
            success = True
            time.sleep(7)
        except:
            continue

    # Read the list of contacts
    f = open(f"lists/{profile}/{profile}List.txt", "r", encoding="utf-8")
    contacts = f.readlines()
    f.close()

    # Message each contact
    list.message(driver, contacts, profile)
    driver.quit()

# Each profile runs in a different time of the day
while True:
    agora = datetime.now()
    if agora.hour >= 7 and agora.hour <= 8:
        main("thiago")
    elif agora.hour >= 10 and agora.hour <= 11:
        main("pedro")
    elif agora.hour >= 13 and agora.hour <= 14:
        main("flavia")