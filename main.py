import time
import driver as d
import utils
import list
import time
from datetime import datetime

def main(profile):
    driver = d.set(profile)
    driver.get("https://web.whatsapp.com")

    with open(f"lists/{profile}/addedContacts.txt", "r", encoding="utf-8") as addedContactsFile:
        contacts = addedContactsFile.read().split("\n")

    list.message(driver, contacts, profile)
    driver.quit()


main("flavia")

while True:
    agora = datetime.now()

    if agora.hour == 16 or agora.hour == 8:
        main("thiago")
        # main("pedro")
        # main("flavia")
        time.sleep(3600)

    time.sleep(57)

# main("thiago")
# main("pedro")




# flavia logado como thiago
# main("pedro")
# main("flavia")