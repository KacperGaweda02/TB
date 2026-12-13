from eth_account import Account
from eth_keys import keys
from eth_utils import keccak, to_checksum_address

Account.enable_unaudited_hdwallet_features()

account, mnemonic = Account.create_with_mnemonic()
print("Fraza odzyskiwania:")
print(mnemonic)
print("-" * 60)

for i in range(3):
    acct = Account.from_mnemonic(mnemonic, account_path=f"m/44'/60'/0'/0/{i}")
    print(f"Konto {i}: {acct.address} | klucz: {acct.key.hex()[:8]}...")

print("-" * 60)

acct0 = Account.from_mnemonic(mnemonic, account_path="m/44'/60'/0'/0/0")

priv_key = keys.PrivateKey(acct0.key)
pub_key = priv_key.public_key
pub_key_bytes = pub_key.to_bytes()

print(f"Klucz publiczny konta 0 (64 bajty):\n{pub_key.to_hex()}\n")

address_bytes = keccak(pub_key_bytes)[-20:]
manual_address = to_checksum_address(address_bytes)

print(f"Adres zwrócony przez bibliotekę: {acct0.address}")
print(f"Adres obliczony samodzielnie:    {manual_address}")
print(f"Czy adresy są identyczne?:       {acct0.address == manual_address}")