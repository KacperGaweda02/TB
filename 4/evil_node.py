from flask import Flask, jsonify
from blockchain import Blockchain

app = Flask(__name__)
fake = Blockchain(difficulty=4)

print("Budowanie sfałszowanego łańcucha")

for _ in range(7):
    fake.mine("attacker")

fake.chain[1]["transactions"][0]["amount"] = 1000

for i in range(1, len(fake.chain)):
    fake.chain[i]["previous_hash"] = fake.hash(fake.chain[i - 1])
    fake.proof_of_work(fake.chain[i])

print("Łańcuch gotowy. Uruchamiam złośliwy węzeł na porcie 5003.")


@app.get("/chain")
def chain():
    return jsonify({"chain": fake.chain, "length": len(fake.chain)}), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003)