import requests # =importing requests library to make HTTP requests
from datetime import datetime #= Import the year the user is currently in

vin_history = {} # dictionary to store the history of VINs decoded

#function to add Install Data
def add_install_data(vin):
    print("\n === Add Install Data ===")

    while True:
        graphics = input("Graphics Installed? (yes/no): ").strip().lower()
        if graphics in ("y", "yes"," "):
            graphics = "Yes"
            break
        elif graphics in ("n", "no"):
            graphics = "No"
            break
        else:
            print("Invalid input. Please enter 'yes' or 'no'.")
    print("\nSelect Campaign Installed:")
    print("1) Heat Mitigation")
    print("2) Woah Time")
    print("3) Other")

    while True:
        campaign = input("Select a campaign (1-3 ").strip()
        if campaign == "1":
            campaign = "Heat Mitigation"
            break
        elif campaign == "2":
            campaign = "Woah Time"
            break
        elif campaign == "3":
            campaign = input("Enter campaign name: ")
            break
        else:
            print("Invalid input. Please enter '1', '2', or '3'.")
    notes = input("Additional Notes: ")

    #Save data to vin history
    vin_history[vin]["work_history"].append({
        "graphics_installed": graphics,
        "campaign": campaign,
        "notes": notes,
        "date": datetime.now().strftime("%m/%d/%Y")
    })

    print("Install data added successfully.")

def decode_vin(vin, allow_repeat=False): 

    if vin in vin_history and not allow_repeat: #checking to see if the vin has already been stored in the history
        print("This VIN has already been decoded.")
        return

    url = 'https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/' + vin + '?format=json' # URL for the NHTSA API

    try:
        response = requests.get(url, timeout=15)
    except requests.RequestException:
        print("Error: Could not connect to the NHTSA API.")
        return

    # the code 200 shows that the request was successful
    if response.status_code == 200: 
        data = response.json() # parsing the json response from the api
        result = data["Results"][0] # get the first result from the response

        key_fields = ["Make", "Model", "ModelYear"] #defining the key fields to be displayed 
        if all (result[field] == "" for field in key_fields): # checking if the key fields are empty
            print("Error: No data found for the provided VIN.")
            return
        
        #store the more Data we need in History
        model = result["Make"] or "Unknown Model"
        vin_history.setdefault(vin, {
            "year": result["ModelYear"],
            "make": result["Make"],
            "model": result["Model"],
            "fleet_number": "",
            "customer": "",
            "graphics": [],
            "work_history": [] })    

    #vehicle information/summary

        print("\n🚗 Vehicle Information:", vin)
        print("~=============================~")
        print("Make:             ", result["Make"] or "UNAVAILABLE")
        print("Model:            ", result["Model"] or "UNAVAILABLE")
        print("Model Year:       ", result["ModelYear"] or "UNAVAILABLE")
        print("Manufacturer:     ", result["Manufacturer"] or "UNAVAILABLE")
        print("Engine Model:     ", result["EngineModel"] or "UNAVAILABLE")
        print("Engine Cylinders: ", result["EngineCylinders"] or "UNAVAILABLE")
        print("Fuel Type:        ", result["FuelTypePrimary"] or "UNAVAILABLE")
        print("Vehicle Type:     ", result["VehicleType"] or "UNAVAILABLE")
        print("Plant City:       ", result["PlantCity"] or "UNAVAILABLE")
        model_year = result["ModelYear"]
        if model_year.isdigit():
            vehicle_age = datetime.now().year - int(model_year)
            print("Vehicle Age:      ", str(vehicle_age) + " years" if vehicle_age >= 0 else "Upcoming model year")
        else:
            print("Vehicle Age:       UNAVAILABLE")
        print("~=============================~")

        if vin_history[vin]["work_history"]:
            print("\nWork History for this VIN:")
            for entry in vin_history[vin]["work_history"]:
                print("Graphics Installed: ", entry.get("graphics_installed", "N/A"))
                print("Campaign:           ", entry.get("campaign", "N/A"))
                print("Notes:              ", entry.get("notes", "N/A"))
                print("Date:               ", entry.get("date", "N/A"))
                print("~=============================~")

        #ask to add install data
        add_data = input("Do you want to add install data? (yes/no): ").strip().lower()
        if add_data in ("y", "yes"):
            add_install_data(vin)

    else:
        print("Error: Could not connect to the NHTSA API.")

#validating the VIN format (17 characters letters & numbers)
def is_valid_vin(vin):
    if len(vin) != 17:
        print("\nError: VIN must be 17 characters long.")
        return False
    elif not vin.isalnum(): #checking if the VIN contains only letters and numbers
        print("\nError: VIN must contain only letters and numbers.")
        return False
    elif vin.isdigit(): #cannot be all numbers
        print("\nError: VIN cannot be only numbers. Must include letters.")
        return False
    elif vin.isalpha(): #cannot be all letters
        print("\nError: VIN cannot be only letters. Must include numbers.")
        return False
    else:
        return True

# Function to view previously decoded VINs
def input_history():
    if not vin_history:
        print("No VINs decoded yet.")
        return

    print("\nPreviously Decoded VINs: ")
    vin_list = list(vin_history.keys()) # get the keys from the vin_history dictionary

    for i in range(len(vin_list)):

        vin = vin_list[i] # get the VIN from the list at index i
        model = " ".join(vin_history[vin][field] or "Unknown" for field in ("year", "make", "model")) # try to get the decoded model from the vin_history dictionary
        #printing the VIN and its corresponding model and make
        print("{}. {} (VIN: {})".format(i + 1, model, vin))

    while True: #back option
        choice = input("\nSelect a number to re-view details or type 'back' to return to menu: ").strip().lower()

        if choice == "back":
            break
        elif choice.isdigit():
            index = int(choice) - 1 #converts the user's input (string) to an integer and subtracts 1 to get the correct index
            if 0 <= index < len(vin_list): #checks the index is within the range of the vin_list
                selected_vin = vin_list[index] # get the selected VIN from the list
                decode_vin(selected_vin, allow_repeat=True) # decode the selected VIN
                break
            else:
                print("\ninvalid choice. Try Again.") 
        else:
            print("\nPlease enter a valid number or 'back' to return to the menu.")
    

#function to delete a VIN from the history
def delete_vin():
    if not vin_history: #checking if the vin_history is empty
        print("VIN history is empty. Nothing to delete.")
        return
    
    print("\n Previously Decoded VINs:")

    vin_list = list(vin_history.keys()) #get the keys from the vin 
    index = 0 #initializing the index to 0

    while index <len(vin_list):
        vin = vin_list[index] #get the vin from the list 
        model = " ".join(vin_history[vin][field] or "Unknown" for field in ("year", "make", "model")) #fetching the decoded model from the history dictionary
        print(str(index + 1) + ". " + model + " (VIN: " + vin + ")") #printing the vin and its corresponding model
        index += 1 #incrementing the index by 1

    while True: 
        choice = input("\nType the number of the VIN to delete or 'back': ").strip().lower()
        if choice == "back":
            break

        elif choice.isdigit():
            selected_index = int(choice) - 1 #converting the user's input to an int and subtracting 1 to get the corrrect index
            if selected_index >= 0 and selected_index < len(vin_list): #checks to make sure the selected index is within range
                selected_vin = vin_list[selected_index] #get the selected VIN from the list
                
                confirm = input("\nAre you sure you want to delete VIN " + selected_vin + "? (yes/no): ").strip().lower() #confirming the deletion
                if confirm == "yes" or confirm == "y":
                    del vin_history[selected_vin]
                    print("\nVIN " + selected_vin + " has been deleted from history.")
                    break
                elif confirm == "no" or confirm == "n": 
                    print("\nDeletion of VIN " + selected_vin  + " cancelled.")
                break
            else:
                print("\nInvalid choice. Please type 'yes' or 'no'.")
        else:
            print("\nPlease enter a valid number or type 'back'.")
    


#main funct to run the program
def main():
    print("Welcome to VIN Scanner Pro!")

    #ask the user for input for their name
    user_name = input("Please enter your name to start your session: ").strip().title()
    print("\nHello, " + user_name + "! Let's decode some VINs.\n")


    while True: # loop to ask for uer input
        print("\n ~========= Menu =========~")
        print("1) VIN Lookup")
        print("2) View VIN History")
        print("3) Delete a VIN from History")
        print("4) Exit")
        print("~==========================~") #stylizing the menu
        
        #taking the user input for the menu
        choice = input("Select an Option (1-4): ").strip() #taking the user input and stripping whitespace

        #ask the user for choice
        if choice == "1": #vin decoding option
            while True: #loop to ask for a VIN
                print("Type 'back' to return to the menu.\n")
                vin = input("\nEnter a 17-character VIN (or type 'back' to return to menu): ").strip().upper()

                if vin.lower() == "back":
                    break
                #option 1: decode vin
                elif is_valid_vin(vin):
                    decode_vin(vin)
                else:
                    print("Invalid VIN. Please try again.")

        #option 2: vin history
        elif choice == "2": 
            input_history()

        #option 3: delete vin
        elif choice == "3": 
            delete_vin()

        #option 4: exit
        elif choice == "4": #exit option
            print("\nGoodbye", user_name + "!", "Thank you for using the VIN Scanner Pro!")
            break 
        else: #if the user enters an invalid option
            print("Invalid choice. Please select a valid option (1-4).")


#start the program
if __name__ == "__main__":
    main() # calling the main function to run the program
