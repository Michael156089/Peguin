from wallet import Wallet
from uniswap import Uniswap


class WalletManager:
    def __init__(self):
        self.wallets = []
    
    def add_wallet(self, wallet: Wallet):
        self.wallets.append(wallet)
    

def swap_coins(wallet: Wallet, from_coin: str, to_coin: str, amount: float):
    # Configure Uniswap
    uniswap = Uniswap(address=wallet.address, private_key=wallet.private_key, version=2)
    # Exemple : swap USDT to DOGE
    tx = uniswap.make_trade(from_coin, to_coin, amount)
    return tx

# Exemple d'utilisation
if __name__ == "__main__":
    manager = WalletManager()
    wallet = manager.get_wallet(0)  # Exemple
    tx = swap_coins(wallet, 'USDT', 'DOGE', 1.0)
    print(f"Swap effectué : {tx}")
