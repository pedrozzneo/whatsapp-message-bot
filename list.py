from selenium.webdriver.common.by import By
import utils
import time
import random
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

def message(driver, contacts, profile):
    # Path to get the images from
    clipboardPath = fr"C:\Users\pedro\Documents\Code\whatsapp\images\{profile}"
    
    i = 0
    while  i < 50:
        time.sleep(random.randint(5, 30))
        try:
            # Get the last contact in the list
            contact = contacts.pop(-1)
            print(contact)

            # Search for the contact
            utils.search(contact, driver)
            time.sleep(random.randint(5, 30))

            # Find the right contact reference and click it
            reference = 2
            name = []

            while name != contact:
                element = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, f"(//div[@class='x10l6tqk xh8yej3 x1g42fcv'])[{reference}]"))
                )
                print(f"name: {name} contact: {contact}")
                name = element.text.split('\n')[0].strip()
                reference += 1
                
                # 10 is the maximum attemps
                if reference == 10:
                    element = None
                    break

            element.click()
            print("clicked")
            time.sleep(random.randint(5, 30))

            # Make the input field empty
            ActionChains(driver).key_down(Keys.CONTROL).send_keys("a").key_up(Keys.CONTROL).send_keys(Keys.BACKSPACE).perform()

            # Copy the image
            utils.imageToClipboard(clipboardPath)

            # Paste it
            ActionChains(driver).key_down(Keys.CONTROL).send_keys("v").key_up(Keys.CONTROL).perform()
            time.sleep(random.randint(5, 30))

            # Send it
            try:
                # Portuguese
                send_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//div[@aria-label='Enviar']"))
                )
            except:
                # English
                send_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, 'div[aria-label="Send"]'))
                )
            send_button.click()
            time.sleep(random.randint(5, 30))

            # Get the file list path
            # list_file_path = f"lists/{profile}/{profile}List.txt"
            
            # # Open the file and read the lines
            # f = open(list_file_path, "r", encoding="utf-8")
            # lines = f.readlines()
            # f.close()

            # # Remove the contact
            # lines.pop(-1)

            # Write the new list to the file
            # f = open(list_file_path, "w", encoding="utf-8")
            # for line in lines:
            #     f.write(line)
            # f.close()

            i += 1
            print(f"Mensagem para {contact} - {i} bem sucedida, {len(contacts)} restantes")

        except Exception as e:
            print(f"❌ Erro ao enviar mensagem para {contact}: {e}") 
            continue           

def build(driver):
    addedContacts = []
    removedContacts = []
    errors = []
    equalNames = []
    groupCount = 0
    validGroup = None

    end = False
    while not end:
        # Find the group of contacts
        try:
            # log
            groupCount += 1
            print(f"\ncollecting contacts from group {groupCount} ... \n")

            # The list is loaded through groups
            group = WebDriverWait(driver, 30).until(
                EC.visibility_of_all_elements_located((By.XPATH, "//div[@class='x10l6tqk xh8yej3 x1g42fcv']"))
            )
            contactsAmount = len(group)
            print(f"contacts in this group: {contactsAmount}")

            distance = group[1].location['y']  - group[0].location['y']
        except Exception as e:
            print(f" ❌ unable to find a group of contacts {str(e)}")
            errors.append("unable to find a group of contacts")
        
        # Transfer the names of the group to the array
        for i in range(contactsAmount):
            try:
                # Extract the name of the contact
                name = group[i].text.split('\n')[0].strip()

                # Extract the location of the contact
                location = group[i].location['y']
            except:
                print("❌ unable to interact with contact")
                errors.append("unable to interact with contact")
                validGroup = False
                break
            
            # Means I reached the last contact of the group successfuly
            if i == (contactsAmount - 1):
                validGroup = True

            # Check for stop condition
            if name.lower() == "messages" or name.lower() == "mensagens":
                # Signalize the end of the loop
                end = True
                print("MESSAGES found, stop looking for other contacts")
                break

            # Check if the contact should not be added
            if "excluir" in name.lower() or "mec med" in name.lower() or name.lower() == "contacts" or name.lower() == "chats" or name.lower() == "conversas" or "fibra" not in name.lower() or "mec med" in name.lower():
                # Show the contact that will be skipped
                print(f"{i} - skipping contact: {name}")

                # Add the contact to the removed contacts array for further check
                removedContacts.append(name)
                continue
        
            # Add the contact to the array only if its new
            if name not in addedContacts:
                addedContacts.append(name)    
                print(f" {i} - {name} added at {location}")
            else:
                equalNames.append(name)
                print(f" {i} - {name} already on list at {location}")

        # Try again cause the group didnt work
        if validGroup == False:
            groupCount -= 1
            continue

        # Quit the loop
        if end:
            print("End of contacts reached.")
            for i in range(10):
                addedContacts.pop(-1)
                addedContacts.pop(-1)
                addedContacts.pop(-1)
            break

        # Scroll down to the next group of contacts
        if groupCount == 1:
            scroll_amount = distance * (contactsAmount + 7)
        else:
            scroll_amount = distance * (contactsAmount) 
        utils.scroll_inside_div_js(driver, scroll_amount)

        # Wait for the DOM to make this instance stale, giving room for the new one
        WebDriverWait(driver, 30).until(EC.staleness_of(group[0]))
        print("Old group become stale, looking for new one...")

    return addedContacts, removedContacts, errors, equalNames
