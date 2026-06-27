from kiteconnect import KiteConnect

API_KEY = "26zz3lhnxqlq6w17"
API_SECRET = "lidu7i2qm6a6eb5jgqnlkkcaauab97bu"   # Use your regenerated secret

kite = KiteConnect(api_key=API_KEY)

print("Login URL:")
print(kite.login_url())

request_token = input("Paste request_token: ").strip()

data = kite.generate_session(
    request_token=request_token,
    api_secret=API_SECRET
)

kite.set_access_token(data["access_token"])

print("Access Token:", data["access_token"])

profile = kite.profile()
print(profile)

with open("access_token.txt", "w") as f:
    f.write(data["access_token"])