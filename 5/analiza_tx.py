import math
import requests

API = "https://mempool.space/api"


def analizuj_transakcje(txid: str) -> None:
    tx = requests.get(f"{API}/tx/{txid}", timeout=10).json()
    tip_height = int(requests.get(f"{API}/blocks/tip/height", timeout=10).text)

    is_coinbase = any(vin.get("is_coinbase", False) for vin in tx["vin"])
    total_out = sum(vout["value"] for vout in tx["vout"])
    vsize = math.ceil(tx["weight"] / 4)

    confirmed = tx["status"].get("confirmed", False)
    block_height = tx["status"].get("block_height")
    confirmations = (tip_height - block_height + 1) if confirmed and block_height is not None else 0

    print(f"=== Transakcja: {txid} ===")
    print(f"Typ:           {'COINBASE (nagroda za blok)' if is_coinbase else 'Standardowa'}")
    print(f"Liczba wejść:  {len(tx['vin'])}, liczba wyjść: {len(tx['vout'])}")

    if is_coinbase:
        print("Suma wejść:    brak (nowo wygenerowane monety + opłaty z bloku)")
        print(f"Suma wyjść:    {total_out / 1e8:.8f} BTC")
        print("Opłata:        0.00000000 BTC (transakcja coinbase nie płaci opłaty)")
    else:
        total_in = sum(vin["prevout"]["value"] for vin in tx["vin"])
        fee = total_in - total_out
        print(f"Suma wejść:    {total_in / 1e8:.8f} BTC")
        print(f"Suma wyjść:    {total_out / 1e8:.8f} BTC")
        print(f"Opłata:        {fee / 1e8:.8f} BTC ({fee / vsize:.1f} sat/vB)")

    print(f"Blok tx:       {block_height if confirmed else 'niepotwierdzona (mempool)'}")
    print(f"Najnowszy blok:{tip_height}")
    print(f"Potwierdzenia: {confirmations}")

    print("\n--- Wejścia ---")
    for i, vin in enumerate(tx["vin"]):
        if vin.get("is_coinbase") or vin.get("prevout") is None:
            print(f"Wejście {i}: coinbase (brak prevout i adresu)")
        else:
            prev = vin["prevout"]
            print(
                f"Wejście {i}: {prev['scriptpubkey_type']}",
                prev.get("scriptpubkey_address") or "brak adresu",
                prev["value"],
                "sat",
            )

    print("\n--- Wyjścia ---")
    for i, vout in enumerate(tx["vout"]):
        print(
            f"Wyjście {i}: {vout['scriptpubkey_type']}",
            vout.get("scriptpubkey_address") or "brak adresu",
            vout["value"],
            "sat",
        )
    print()


if __name__ == "__main__":
    analizuj_transakcje("b351608fd4993a803f4c470c54300126ac5d01132be942e3727c44b2e937926d")
    analizuj_transakcje("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")