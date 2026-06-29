from kiteconnect import KiteConnect

# Replace these with your actual keys
api_key = "hp4adm57ubvxwbxr"
api_secret = "az7zrgdjcsfljgca6dsblc8isdb15xbw"

kite = KiteConnect(api_key=api_key)

# Step 1: Print login URL
print("Login to Zerodha and get the request token from the redirect URL:")
print(kite.login_url())

# Step 2: Paste the request_token you get after login
request_token = input("Enter the request_token from the URL: ").strip()

# Step 3: Generate the access token
session_data = kite.generate_session(request_token, api_secret=api_secret)
access_token = session_data["access_token"]

print("\n✅ Your access token is:")
print(access_token)


