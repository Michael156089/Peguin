import os 
import secrets
import json
import base64
from typing import Dict, List, Optional
from dataclasses import dataclass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from web3 import Web3
from eth_account import Account
from tronpy import Tron
from tronpy.keys import PrivateKey
 



# wallet.py 

import os
import secrets
import json
import base64
from typing import Dict, List, Optional
from dataclasses import dataclass
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from web3 import Web3
from eth_account import Account

@dataclass
class Wallet:
    address: str  
    private_key: str  
    balance: float = 0.0  
    network: str = 'ethereum'  

def create_wallet(network: str = 'ethereum') -> Wallet:
    private_key = secrets.token_hex(32)
    account = Account.from_key(private_key)
    address = account.address
    return Wallet(address=address, private_key=private_key, network=network)


def encrypt_key_secure(private_key: str, password: str) -> str:
    salt = secrets.token_bytes(16)
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000)
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    f = Fernet(key)
    encrypted = f.encrypt(private_key.encode())
    return base64.urlsafe_b64encode(salt + encrypted).decode()


def decrypt_key(encrypted_key: str, password: str) -> str:
    data = base64.urlsafe_b64decode(encrypted_key.encode())
    salt = data[:16]
    encrypted = data[16:]
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000)
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    f = Fernet(key)
    return f.decrypt(encrypted).decode()

def get_balance(address: str, network: str = 'ethereum') -> float:
    w3 = Web3(Web3.HTTPProvider('https://mainnet.infura.io/v3/b23c91ab98ca4084963ae86daf9ecfbf'))
    if network == 'ethereum':
        usdt_contract = '0xdAC17F958D2ee523a2206206994597C13D831ec7'
        abi = [{"constant": True, "inputs": [{"name": "_owner", "type": "address"}], "name": "balanceOf", "outputs": [{"name": "balance", "type": "uint256"}], "type": "function"}]
        contract = w3.eth.contract(address=usdt_contract, abi=abi)
        return contract.functions.balanceOf(address).call() / (10**6)
    return 0.0


def send_usdt(wallet: Wallet, to_address: str, amount: float, password: str) -> str:
    if amount <= 0 or not Web3.is_address(to_address):
        raise ValueError("Paramètres invalides.")
    private_key = decrypt_key(wallet.private_key, password)
    w3 = Web3(Web3.HTTPProvider('https://mainnet.infura.io/v3/b23c91ab98ca4084963ae86daf9ecfbf'))
    usdt_contract = '0xdAC17F958D2ee523a2206206994597C13D831ec7'
    abi = [{"constant": False, "inputs": [{"name": "_to", "type": "address"}, {"name": "_value", "type": "uint256"}], "name": "transfer", "outputs": [{"name": "", "type": "bool"}], "type": "function"}]
    contract = w3.eth.contract(address=usdt_contract, abi=abi)
    nonce = w3.eth.get_transaction_count(wallet.address)
    txn = contract.functions.transfer(to_address, int(amount * (10**6))).build_transaction({'chainId': 1, 'gas': 100000, 'gasPrice': w3.to_wei('20', 'gwei'), 'nonce': nonce})
    signed_txn = w3.eth.account.sign_transaction(txn, private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
    return tx_hash.hex()


def add_coin_to_wallet(wallet: Wallet, coin_symbol: str, contract_address: str):
    wallet.coins[coin_symbol] = contract_address
    return f"Coin {coin_symbol} ajouté."

def create_wallet_for_coin(coin_symbol: str, network: str = 'ethereum') -> Wallet:
    return create_wallet(network)


if __name__ == "__main__":
    
    wallet = create_wallet()
    print(f"Adresse : {wallet.address}")
    
    password = "ton_mot_de_passe_sécurisé"
    encrypted_key = encrypt_key_secure(wallet.private_key, password)
    wallet.private_key = encrypted_key  # Met à jour avec la version chiffrée
    
    # Vérifie le solde
    wallet.balance = get_balance(wallet.address)
    print(f"Solde : {wallet.balance} USDT")
    
    