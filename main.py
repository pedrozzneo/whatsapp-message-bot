import time
import driver as d
import utils
import list
import time
from datetime import datetime

def main(profile):
    with open(f"lists/{profile}/addedContacts.txt", "r", encoding="utf-8") as addedContactsFile:
        contacts = [line.strip() for line in addedContactsFile.read().split("\n") if line.strip()]

    if not contacts:
        print(f"Lista de {profile} vazia, nada para enviar")
        return

    driver = d.set(profile)
    driver.get("https://web.whatsapp.com")

    list.message(driver, contacts, profile)
    driver.quit()


while True:
    agora = datetime.now()

    if agora.hour == 14 or agora.hour == 9:
        main("thiago")
        # main("pedro")
        # main("flavia")
        time.sleep(3600)

    time.sleep(57)


