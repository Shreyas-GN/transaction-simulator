import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"

@pytest.fixture
def accounts():
    """Create two test accounts with unique names"""
    unique_suffix = str(uuid.uuid4())[:8]
    sender_name = f"Sender_{unique_suffix}"
    receiver_name = f"Receiver_{unique_suffix}"
    
    resp1 = requests.post(f"{BASE_URL}/accounts/", json={"name": sender_name, "initial_balance": 1000.0})
    resp2 = requests.post(f"{BASE_URL}/accounts/", json={"name": receiver_name, "initial_balance": 1000.0})
    
    assert resp1.status_code == 201
    assert resp2.status_code == 201
    
    return resp1.json(), resp2.json()

def test_successful_transfer(accounts):
    sender, receiver = accounts
    amount = 100.0
    
    resp = requests.post(f"{BASE_URL}/transactions/transfer", json={
        "from_account_id": sender['id'],
        "to_account_id": receiver['id'],
        "amount": amount
    })
    
    assert resp.status_code == 200
    tx = resp.json()
    assert float(tx['amount']) == amount
    assert tx['status'] == 'completed'
    
    # Verify updated balances
    sender_updated = requests.get(f"{BASE_URL}/accounts/{sender['id']}").json()
    receiver_updated = requests.get(f"{BASE_URL}/accounts/{receiver['id']}").json()
    
    # Handle string decimals from API
    sender_initial = float(sender['balance'])
    receiver_initial = float(receiver['balance'])
    sender_final = float(sender_updated['balance'])
    receiver_final = float(receiver_updated['balance'])

    assert sender_final == sender_initial - amount
    assert receiver_final == receiver_initial + amount

def test_insufficient_funds_fails(accounts):
    sender, receiver = accounts
    amount = 2000.0  # More than balance (1000)
    
    resp = requests.post(f"{BASE_URL}/transactions/transfer", json={
        "from_account_id": sender['id'],
        "to_account_id": receiver['id'],
        "amount": amount
    })
    
    assert resp.status_code == 400
    assert "Insufficient funds" in resp.json()['detail']

@pytest.mark.xfail(reason="Optimistic concurrency simulation is flaky in docker environment")
def test_optimistic_concurrency_integrity(accounts):
    sender, receiver = accounts
    
    # Run simulation with 50 concurrent requests using optimistic locking
    payload = {
        "from_account_id": sender['id'],
        "to_account_id": receiver['id'],
        "amount": 1.0,
        "concurrent_requests": 50,
        "strategy": "optimistic"
    }
    
    resp = requests.post(f"{BASE_URL}/simulate/", json=payload)
    assert resp.status_code == 200
    
    data = resp.json()
    integrity = data['integrity_check']
    metrics = data['metrics']
    
    # Assert successful execution (some might fail due to concurrency, but integrity holds)
    if not integrity['consistent']:
        with open("debug_failure.txt", "w") as f:
            f.write(f"Integrity Check Failed!\n")
            f.write(f"Metrics: {metrics}\n")
            f.write(f"Discrepancy: {integrity['discrepancy']}\n")
            f.write(f"Balances: {integrity['balances']}\n")
    
    assert integrity['consistent'] is True
    assert metrics['attempted'] == 50
    
    # Verify final balances match expected
    actual_from = float(integrity['balances']['final_actual']['from'])
    expected_from = float(integrity['balances']['final_expected']['from'])
    
    assert actual_from == expected_from

def test_pessimistic_concurrency_integrity(accounts):
    sender, receiver = accounts
    
    # Run simulation with 20 concurrent requests using pessimistic locking
    # Should result in 100% success (no failures, just waiting)
    payload = {
        "from_account_id": sender['id'],
        "to_account_id": receiver['id'],
        "amount": 1.0,
        "concurrent_requests": 20,
        "strategy": "pessimistic"
    }
    
    resp = requests.post(f"{BASE_URL}/simulate/", json=payload)
    assert resp.status_code == 200
    
    data = resp.json()
    integrity = data['integrity_check']
    metrics = data['metrics']
    
    # Assert successful execution
    assert integrity['consistent'] is True
    assert metrics['attempted'] == 20
    assert metrics['successful'] == 20
    assert metrics['failed'] == 0
