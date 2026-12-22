import unittest
from calculations import load_data, interest_rate_gap, liquidity_gaps


class RiskDashboardTests(unittest.TestCase):
    def test_sql_aggregation(self):
        repricing, cashflows = load_data()
        short_term = repricing[repricing["Bucket"] != "Over 365 days"]
        self.assertEqual(short_term["Assets"].sum(), 600)
        self.assertEqual(short_term["Liabilities"].sum(), 800)
        self.assertEqual(cashflows["Bucket"].tolist(),
                         ["0-30 days", "31-90 days", "91-180 days", "181-365 days"])

    def test_rate_increase(self):
        self.assertEqual(interest_rate_gap(600, 800, 200), (-200, -4))

    def test_rate_decrease(self):
        self.assertEqual(interest_rate_gap(600, 800, -200), (-200, 4))

    def test_zero_shock(self):
        self.assertEqual(interest_rate_gap(600, 800, 0), (-200, 0))

    def test_liquidity_gaps(self):
        _, cashflows = load_data()
        results = liquidity_gaps(cashflows, 100)
        self.assertEqual(results["Liquidity gap"].tolist(), [-80, -50, 100, 50])
        self.assertEqual(results["Cumulative gap"].tolist(), [-80, -130, -30, 20])
        self.assertEqual(results["Cash balance"].min(), -30)

    def test_larger_buffer(self):
        _, cashflows = load_data()
        self.assertEqual(liquidity_gaps(cashflows, 150)["Cash balance"].min(), 20)


if __name__ == "__main__":
    unittest.main()
