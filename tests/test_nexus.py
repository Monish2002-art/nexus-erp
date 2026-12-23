import os
import tempfile
import unittest

from database.connection import transaction
from database.setup import initialize, seed_demo_data
from services.erp_service import ERPService
from utils.exceptions import InsufficientStockError


class NexusERPTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(suffix=".db")
        os.close(handle)
        os.unlink(self.path)
        initialize(self.path)

    def tearDown(self):
        if os.path.exists(self.path):
            os.unlink(self.path)

    def test_initialize_and_seed(self):
        self.assertTrue(seed_demo_data(self.path))
        with transaction(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM roles").fetchone()[0], 5)
            self.assertGreater(db.execute("SELECT COUNT(*) FROM customers").fetchone()[0], 0)

    def test_sale_updates_stock(self):
        seed_demo_data(self.path)
        with transaction(self.path) as db:
            customer = db.execute("SELECT id FROM customers LIMIT 1").fetchone()["id"]
            product = db.execute("SELECT id,quantity FROM products LIMIT 1").fetchone()
        before = product["quantity"]
        ERPService(self.path).create_sale(customer, [(product["id"], 1)])
        with transaction(self.path) as db:
            after = db.execute("SELECT quantity FROM products WHERE id=?",(product["id"],)).fetchone()[0]
        self.assertEqual(after, before - 1)

    def test_insufficient_stock_rolls_back(self):
        seed_demo_data(self.path)
        with transaction(self.path) as db:
            customer = db.execute("SELECT id FROM customers LIMIT 1").fetchone()["id"]
            product = db.execute("SELECT id FROM products LIMIT 1").fetchone()["id"]
        with self.assertRaises(InsufficientStockError):
            ERPService(self.path).create_sale(customer, [(product, 999999)])


if __name__ == "__main__":
    unittest.main()
