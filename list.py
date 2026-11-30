from selenium.webdriver.common.by import By
import utils
import os
import time
import random
from datetime import datetime
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

def savePending(profile, addedContacts):
    # Rewrite the pending list without the contacts already handled
    with open(f"lists/{profile}/addedContacts.txt", "w", encoding="utf-8") as addedContactsFile:
        for pending in addedContacts:
            addedContactsFile.write(pending + '\n')

def logSent(profile, contact):
    # One contact per line, in the order the messages were sent
    with open(f"lists/{profile}/sentContacts.txt", "a", encoding="utf-8") as sentFile:
        sentFile.write(contact + '\n')

def logFailed(profile, contact, reason):
    # Keep when and why it failed so it can be checked later
    reason = " ".join(str(reason).split())[:300]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(f"lists/{profile}/failedContacts.txt", "a", encoding="utf-8") as failedFile:
        failedFile.write(f"{timestamp} | {contact} | {reason}\n")

def message(driver, addedContacts, profile):
    # Path to get the images from
    clipboardPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images", profile)

    # Never search for an empty name: it would list every chat
    addedContacts[:] = [c.strip() for c in addedContacts if c.strip()]
    
    contador = 0
    quantity = 40
    while addedContacts != [] and contador < quantity:
        time.sleep(10)
        try:
            # Get the first contact in the list
            contact = addedContacts.pop(0)

            success = False
            while not success:
                try:
                    utils.search(contact, driver)
                    success = True
                    time.sleep(10)
                except:
                    continue

            try:
                group = WebDriverWait(driver, 30).until(EC.visibility_of_all_elements_located((By.XPATH, "//div[@class='x10l6tqk xh8yej3 x1g42fcv']")))
                contactsAmount = len(group)
            except Exception as e:
                print(f"unable to find a group of contacts {str(e)}")

            # Only accept a result whose name is exactly the searched contact
            name = None
            for i in range(contactsAmount):
                try:
                    # Get the name of the contact
                    found = group[i].text.split('\n')[0].strip()
                    print(f"{found} was found")
                    if found == contact:
                        name = found
                        break
                except:
                    print("no names")

            if name is None:
                print(f"⚠️ {contact} não encontrado com nome exato, pulando")
                logFailed(profile, contact, "nome exato não encontrado nos resultados da pesquisa")
                savePending(profile, addedContacts)
                continue

            time.sleep(random.randint(5, 10))

            try:
                clicklableContact = WebDriverWait(driver,10).until(EC.element_to_be_clickable((By.XPATH, f'//div[@role="row"][.//span[@title="{name}"]]')))
                clicklableContact.click()
                print("contact clicked")
            except Exception as e:
                # Without the click the image would go to whatever chat is open
                print(f"⚠️ falha ao clicar em {contact}, pulando")
                logFailed(profile, contact, f"falha ao clicar no contato: {type(e).__name__} {e}")
                savePending(profile, addedContacts)
                continue

            # Make the input field empty
            ActionChains(driver).key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).send_keys(Keys.BACKSPACE).perform()

            # Copy the image
            utils.imageToClipboard(clipboardPath)

            # Paste it
            ActionChains(driver).key_down(Keys.CONTROL).send_keys("v").key_up(Keys.CONTROL).perform()
            time.sleep(random.randint(3, 6))

            # Send it
            try:
                # Portuguese
                send_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//div[@aria-label='Enviar']"))
                )
                send_button.click()
            except:
                print("failed portuguese reference")
            
            try:
                # English
                send_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'div[aria-label="Send"]'))
                )
                send_button.click()
            except:
                print("failed english reference")
                actions = ActionChains(driver)
                actions.send_keys(Keys.ENTER).perform()
                
            time.sleep(5)

            # Record the success and remove the contact from the pending list
            logSent(profile, contact)
            savePending(profile, addedContacts)

            contador += 1
            print(f"Mensagem para {contact} - {contador} bem sucedida de {quantity}, {len(addedContacts)} contatos restantes")
        except Exception as e:
            print(f"❌ Erro ao enviar mensagem para {contact}")
            try:
                logFailed(profile, contact, f"{type(e).__name__}: {e}")
                savePending(profile, addedContacts)
            except Exception as logError:
                print(f"não foi possível registrar a falha: {logError}")