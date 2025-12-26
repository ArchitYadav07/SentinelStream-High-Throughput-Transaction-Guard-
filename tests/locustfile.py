import sys
import sys
import os

# Adds the parent directory (SentinelAPI) to the system path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from locust import HttpUser, task, between
from app.schemas import TransactionCreateModel  # Now this works!
import random

class SentinelLoadTest(HttpUser):
    wait_time = between(0.1, 0.5)

    @task
    def create_txn(self):
        # Generate a random transaction using your real schema
        payload = {
            "amount": round(random.uniform(5.0, 1000.0), 2),
            "status": "pending"
        }
        self.client.post("/transactions/1", json=payload)

    @task
    def get_profile(self):
        # This will test your Redis caching logic
        self.client.get("/users/1")