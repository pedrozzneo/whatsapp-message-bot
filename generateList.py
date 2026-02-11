import time
import driver as d
import utils
import list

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
        
    # Build the whole fibra list
    contacts, removedContacts, errors, equalNames= list.build(driver)

    # Print the list
    utils.show(contacts, removedContacts, errors, equalNames)

    # Open the text file referenced by the profile
    file_path = f"lists/{profile}/{profile}List.txt"
    
    # Write the list to the text file
    f = open(file_path, 'w', encoding='utf-8')
    for contact in contacts:
        f.write(f"{contact}\n")
    f.close()
    
    # Close the driver
    driver.quit()

# Choose a profile to generate the list
profile = "thiago"
main(profile)