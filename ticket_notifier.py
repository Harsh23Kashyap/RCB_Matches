import time
import requests  # This library helps us send HTTP requests to the Telegram API
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
# Let's set up the options for Chrome
options = Options()
options.add_argument("--disable-gpu")  # Disable GPU hardware acceleration for better performance
options.add_argument("--no-sandbox")  # This helps bypass the OS security model

# Now, we will initialize the webdriver with the latest ChromeDriver version
try:
    # Attempt to use the latest version of ChromeDriver
    chrome_version = webdriver.Chrome().capabilities['chrome']['chromedriverVersion'].split(' ')[0]
    driver = webdriver.Chrome(service=Service(ChromeDriverManager(chrome_version=chrome_version).install()), options=options)
    print("Successfully initialized Chrome driver with the latest version")
except Exception as e:
    print(f"Error initializing Chrome driver: {e}")
    # If that fails, we will try using a specific version
    try:
        driver = webdriver.Chrome(options=options)
        print("Successfully initialized Chrome driver with the system's ChromeDriver")
    except Exception as e:
        print(f"Error initializing Chrome driver with system ChromeDriver: {e}")
        raise

print("Opening the RCB website...")
driver.get('https://shop.royalchallengers.com/ticket')

time.sleep(5)  # You can adjust this time based on your internet speed

# Now, let's extract the complete HTML of the page
page_html = driver.page_source
print("Successfully extracted the page HTML")

# Create a BeautifulSoup object to parse the HTML
soup = BeautifulSoup(page_html, 'html.parser')

# Find all match information blocks on the page
matches = soup.find_all('div', class_='css-q38j1a')
output = [] 

for match in matches:
    # Extract the Date and Time of the match
    date_time = match.find('p', class_='chakra-text css-1nm99ps')
    if date_time:
        date_time = date_time.text.strip()
    
    # Extract the names of the Teams
    teams = match.find_all('p', class_='chakra-text css-10rvbm3')
    if teams:
        team_1 = teams[0].text.strip()
        team_2 = teams[1].text.strip()
    
    # Extract the Price Range for the tickets
    price_range = match.find('span', class_='css-1eveppl')
    if price_range:
        price_range = price_range.text.strip()
    
    # Let's format the match details and add them to our output list
    output.append(f"Match: {team_1} VS {team_2}")
    output.append(f"Date and Time: {date_time}")
    output.append(f"Price Range: {price_range}")
    output.append("-" * 41)
# Read the last line from matchHistory.txt
try:
    with open('matchHistory.txt', 'r') as file:
        previous_matches = file.read()
        print("Successfully loaded previous match history")
except FileNotFoundError:
    previous_matches = ""
    print("No previous match history found")
except Exception as e:
    previous_matches = ""
    print(f"Error reading match history: {e}")


# Compare previous matches with current output
current_matches = "\n".join(output)
if previous_matches == current_matches:
    print("No changes detected in match listings")
else:
    print("New changes detected in match listings!")
    with open('matchHistory.txt', 'w') as file:
        file.write("\n".join(output))

# Split both previous and current matches into lines
prev_lines = previous_matches.strip().split('\n') if previous_matches else []
curr_lines = current_matches.strip().split('\n')

# Group lines into match blocks (4 lines per match including separator)
def group_into_matches(lines):
    matches = []
    current_match = []
    for line in lines:
        current_match.append(line)
        if line.startswith('---'): # Found separator line
            if len(current_match) == 4:  # Valid match block
                matches.append('\n'.join(current_match))
            current_match = []
    return matches

prev_matches = group_into_matches(prev_lines)
curr_matches = group_into_matches(curr_lines)

# Find new matches
new_matches = [] 
old_matches = []
for match in curr_matches:
    if match not in prev_matches:
        new_matches.append(match)
    else:
        old_matches.append(match)

# Print new matches in a formatted way
if new_matches:
    print("\nNEW MATCHES FOUND! CHECK TICKETS FOR THESE MATCHES:")
    print("=" * 50)
    for match in new_matches:
        match_lines = match.split('\n')
        print(f"\n{match_lines[0].upper()}")  # Match teams in caps
        print(f"{match_lines[1]}")    # Date and time
        print(f"{match_lines[2]}")    # Price range
        print(match_lines[3])         # Separator
        print("THIS IS A NEW MATCH FOUND! CHECK TICKETS FOR THIS MATCH!")
        print("=" * 50)
else:
    print("\nNo new matches found")

# Combine all match details into a single string for display
matches_info = "IMPORTANT: These matches are listed on their website. You can check their tickets at: https://shop.royalchallengers.com/ticket\n\n"

# Add notification for new matches at the start of matches_info
if new_matches:
    matches_info += "🚨 NEW MATCHES FOUND! CHECK TICKETS FOR THESE MATCHES! 🚨\n\n"
    for match in new_matches:
        match_lines = match.split('\n')
        matches_info += "🚨 NEW MATCH DETAILS! 🚨  \n"
        matches_info += f"{match}\n"

if old_matches:
    matches_info += "\n\n"
    for match in old_matches:
        match_lines = match.split('\n')
        matches_info += f"{match}\n"

# Print all the match information at once
print(matches_info)

# Function to send a message to a Telegram chat
def send_telegram_message(bot_token, chat_id, message):
    """This function sends a message to a specified Telegram chat"""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    params = {
        'chat_id': chat_id,
        'text': message
    }
    response = requests.get(url, params=params)
    if response.status_code == 200:
        print("Message sent to Telegram successfully!")
    else:
        print(f"Failed to send message to Telegram. Status code: {response.status_code}")

# Import your Telegram Bot token and chat ID from the tokens file
from tokens import bot_token, chat_id

# Now, let's send the match details to Telegram
send_telegram_message(bot_token, chat_id, matches_info)

# We will close the browser after a brief pause
time.sleep(2)  # Wait a moment to observe the result

# # Step 1: Open the base domain to set the session cookies
# driver.get("https://shop.royalchallengers.com")
# time.sleep(5)  # Wait for the page to load fully

# # Step 2: Load the cookies manually extracted
# cookies = [
#     {"name": "_gcl_au", "value": "1.1.1862907956.1744129767", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "_ga", "value": "GA1.1.342824791.1744129768", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "_ga_F2T647MNF2", "value": "GS1.1.1744129767.1.0.1744129767.0.0.0", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "ext_name", "value": "ojplmecpdpgccookcobabopnaifgidhf", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "_clck", "value": "1lb87ng%7C2%7Cfuw%7C0%7C1924", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "rtokn", "value": "eSXUErAoSDc6Qoo9g5AzR3H+DbRjoWyrJhGSkqd44LnY0Kce/7lI0YhmRuYtPrgJXPFKey7V81+zMS+b/wt233ylYuwt2YAZT9cEd/bPVMZO5CJEV0C1hIXLqFK747xigbVAi3BiLrJqDe568hTteQbJQsa5MUpfZa722W64c3sRzsVKz5b40rRM7KMXNC3igJ6angE4S32Izg4QIkVMn4e34GM1hQDJb20GnJBxrJpMwHRN0EmQ/KBDbIoMtGQZmJpBq3eUruFzraR9AKq6O1IHWUpgBEZj0W178l6sqt+i03nvLxOWNTHZ8E8xil5VHQiWYBIQMFoiqXNg06O0pSygdiQPKTIDVijjs8/VGlpRxJIXFgUYtEg70XvOXmj6hUTnmeQzySO7ViFRKrjidJpvR5oljE6wucZPsiuCatU0B3Kv+dIHLWJO+zCytOzlmKqHbb7hpgL9Gb/oSW1+cj4eE8nLx4n2a98/Ri43MPc=", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "_ga_47DT5CSCWH", "value": "GS1.1.1744135123.3.1.1744135343.60.0.0", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "_ga_M00GBFXY2G", "value": "GS1.1.1744139913.1.1.1744139927.46.0.84027624", "domain": "shop.royalchallengers.com", "secure": True},
#     {"name": "_clsk", "value": "sm5aab%7C1744139921272%7C2%7C1%7Ch.clarity.ms%2Fcollect", "domain": "shop.royalchallengers.com", "secure": True}
# ]

# # Clean up duplicate cookies to avoid errors (if any)
# cookie_names = set()
# unique_cookies = []
# for cookie in cookies:
#     if cookie['name'] not in cookie_names:
#         unique_cookies.append(cookie)
#         cookie_names.add(cookie['name'])

# # Add the cookies to the WebDriver's current session
# for cookie in unique_cookies:
#     try:
#         driver.add_cookie(cookie)
#     except Exception as e:
#         print(f"Error adding cookie {cookie['name']}: {e}")

# # Step 3: Wait for cookies to be set and then navigate to the ticket page
# driver.get("https://shop.royalchallengers.com/ticket/3")
# time.sleep(5)  # Wait for the page to load completely
# driver.refresh()

# # Print the document.cookie to see the cookies set in the browser
# cookies = driver.execute_script("return document.cookie;")
# print("Document cookies:", cookies)

# # Perform any further scraping or interaction with the page here
# print("Successfully loaded the page with session cookies.")

time.sleep(5)  # Give some time for the page to load