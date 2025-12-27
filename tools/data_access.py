import json
from typing import Dict, List
from custom_dataclasses import Transaction


async def get_kyc_details(customer_id: str) -> Dict:
    """Retrieve customer KYC profile from database"""
    with open("data/kyc_details.json", 'r') as file:
        data = json.load(file)

    if customer_id in data:
        return data[customer_id]
    else:
        raise ValueError(f"No KYC data found for customer ID: {customer_id}")


async def get_transaction_details(customer_id: str) -> List[Transaction]:
    """Retrieve customer transaction history from database"""
    with open("data/transactions.json", 'r') as file:
        data = json.load(file)
    
    if customer_id in data:
        transactions = data[customer_id]
        return [Transaction(**txn) for txn in transactions]
    else:
        raise ValueError(f"No transaction data found for customer ID: {customer_id}")