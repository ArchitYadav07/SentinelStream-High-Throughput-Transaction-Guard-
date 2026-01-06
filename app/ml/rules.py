class RuleEngine:
    def __init__(self):
        # In a real app, these could be fetched from a DB or Redis
        self.high_value_threshold = 10000.0
        self.max_txns_per_hour = 10

    def evaluate(self, amount: float, txn_count_1h: int) -> list:
        """
        Returns a list of 'flags'. If empty, the transaction passed all rules.
        """
        flags = []

        # Rule 1: High Value Check
        if amount > self.high_value_threshold:
            flags.append("LIMIT_EXCEEDED")

        # Rule 2: Velocity Check (Spamming)
        if txn_count_1h > self.max_txns_per_hour:
            flags.append("VELOCITY_ATTACK")

        return flags