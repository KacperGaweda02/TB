import hashlib
import json
from collections import Counter, defaultdict
from time import time
from urllib.parse import urlparse
import requests


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.current_transactions = []
        self.difficulty = difficulty
        self.nodes = set()
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis = {
            "index": 1,
            "timestamp": 0,
            "transactions": [],
            "nonce": 0,
            "previous_hash": "0" * 64,
        }
        self.chain.append(genesis)

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

    def new_transaction(self, sender, recipient, amount):
        self.current_transactions.append({
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
        })
        return self.last_block["index"] + 1

    def proof_of_work(self, block):
        block["nonce"] = 0
        computed_hash = self.hash(block)
        while not computed_hash.startswith("0" * self.difficulty):
            block["nonce"] += 1
            computed_hash = self.hash(block)
        return computed_hash

    def mine(self, miner_address):
        reward = {"sender": "0", "recipient": miner_address, "amount": 1}

        block = {
            "index": len(self.chain) + 1,
            "timestamp": time(),
            "transactions": [reward] + self.current_transactions,
            "nonce": 0,
            "previous_hash": self.hash(self.last_block),
        }

        self.proof_of_work(block)

        self.current_transactions = []
        self.chain.append(block)
        return block

    def valid_chain(self, chain):
        if not chain or chain[0] != self.chain[0]:
            return False
        for i in range(1, len(chain)):
            previous_block = chain[i - 1]
            current_block = chain[i]

            if current_block["previous_hash"] != self.hash(previous_block):
                return False
            if not self.hash(current_block).startswith("0" * self.difficulty):
                return False
        return True

    def get_balance(self, address, chain=None):
        target_chain = self.chain if chain is None else chain
        balance = 0
        for block in target_chain:
            for tx in block["transactions"]:
                if tx["recipient"] == address:
                    balance += tx["amount"]
                if tx["sender"] == address:
                    balance -= tx["amount"]
        return balance

    def register_node(self, address):
        parsed = urlparse(address)
        if parsed.netloc:
            self.nodes.add(parsed.netloc)
        elif parsed.path:
            self.nodes.add(parsed.path)
        else:
            raise ValueError("Niepoprawny adres węzła")

    def resolve_conflicts(self):
        new_chain = None
        max_length = len(self.chain)

        for node in self.nodes:
            try:
                response = requests.get(f"http://{node}/chain", timeout=5)
            except requests.RequestException:
                continue  # węzeł niedostępny

            if response.status_code != 200:
                continue

            try:
                chain = response.json()["chain"]
                # Nie ufamy polu "length" - liczymy długość samodzielnie
                valid = len(chain) > max_length and self.valid_chain(chain)
            except (ValueError, KeyError, TypeError, IndexError):
                continue  # odpowiedź w niepoprawnym formacie

            if valid:
                max_length, new_chain = len(chain), chain

        if not new_chain:
            return False

        # 1. Znalezienie punktu rozwidlenia między starym a nowym łańcuchem
        fork_index = 0
        while (
            fork_index < len(self.chain)
            and fork_index < len(new_chain)
            and self.chain[fork_index] == new_chain[fork_index]
        ):
            fork_index += 1

        # 2. Zliczenie transakcji (poza coinbase) obecnych już w nowej gałęzi
        def tx_key(tx):
            return (tx["sender"], tx["recipient"], tx["amount"])

        new_branch_txs = Counter()
        for block in new_chain[fork_index:]:
            for tx in block["transactions"]:
                if tx["sender"] != "0":
                    new_branch_txs[tx_key(tx)] += 1

        # 3. Zebranie kandydatów z odrzuconych bloków i obecnej puli oczekujących
        candidates = []
        for block in self.chain[fork_index:]:
            for tx in block["transactions"]:
                if tx["sender"] != "0":
                    candidates.append(tx)
        candidates.extend(self.current_transactions)

        # 4. Podmiana łańcucha i weryfikacja salda nadawcy dla każdej transakcji
        self.chain = new_chain
        recovered = []
        pending_spent = defaultdict(float)

        for tx in candidates:
            key = tx_key(tx)
            if new_branch_txs[key] > 0:
                new_branch_txs[key] -= 1
                continue  # transakcja znajduje się już w nowym łańcuchu

            sender = tx["sender"]
            amount = tx["amount"]
            available = self.get_balance(sender) - pending_spent[sender]

            if available >= amount:
                recovered.append(tx)
                pending_spent[sender] += amount

        self.current_transactions = recovered
        return True


if __name__ == "__main__":
    bc = Blockchain(difficulty=4)

    bc.new_transaction("Test1", "Test2", 12)
    bc.new_transaction("Test3", "Test4", 34)
    bc.mine("Gornik_1")

    bc.new_transaction("Test5", "Test6", 56)
    bc.mine("Gornik_1")

    bc.mine("Gornik_1")

    for block in bc.chain:
        print(f"Index: {block['index']}, Nonce: {block['nonce']}, Hash: {bc.hash(block)}")