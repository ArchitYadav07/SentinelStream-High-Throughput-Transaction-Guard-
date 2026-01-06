from locust import HttpUser, task, between
import random

class SentinelUser(HttpUser):
    # Wait between 1-2 seconds between tasks to simulate realistic load
    wait_time = between(1, 2)

    @task(3)  # This task runs 3x more often than others
    def get_users(self):
        # Matches GET /users
        self.client.get("/users", name="/users")

    @task(2)
    def get_specific_user(self):
        # Matches GET /users/{user_id}
        # Using a fixed ID like 1 for now, or randomize if you have many
        user_id = 1 
        self.client.get(f"/users/{user_id}", name="/users/[id]")

    @task(2)
    def create_transaction(self):
        # Matches POST /transactions/{user_id}
        user_id = 1
        payload = {
            "amount": round(random.uniform(10.0, 500.0), 2),
            "description": "Locust Load Test Transaction",
            "category": "Testing"
        }
        # CRITICAL: Use json= payload to ensure 'Content-Type: application/json'
        self.client.post(f"/transactions/{user_id}", json=payload, name="/transactions/[user_id]")

    @task(1)
    def get_all_transactions(self):
        # Matches GET /transactions
        self.client.get("/transactions", name="/transactions")