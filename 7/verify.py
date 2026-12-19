from eth_account import Account
from eth_account.messages import encode_defunct

message = "Kacper Gawęda 2026-12-19"
signature = "0x949c2cc84269692670e4b1b2ff22e24efdd1112a93710ce63f0795093a29ab1b379002a025f6964110c685218859dd95cbfa75fbc744e1a0772d27fb7e9157641b"

recovered = Account.recover_message(encode_defunct(text=message), signature=signature)
print("Adres podpisującego:", recovered)