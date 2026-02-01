import requests
import sys
import json
from datetime import datetime, timezone, timedelta

class DeliveryAppAPITester:
    def __init__(self, base_url="https://mobile-work-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_user_client = None
        self.test_user_vendor = None
        self.test_product_id = None
        self.test_order_id = None
        self.test_appointment_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
            self.failed_tests.append({"test": name, "error": details})

    def test_api_root(self):
        """Test API root endpoint"""
        try:
            response = requests.get(f"{self.api_url}/")
            success = response.status_code == 200 and "Livraison Express API" in response.json().get("message", "")
            self.log_test("API Root", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("API Root", False, str(e))
            return False

    def test_user_registration(self):
        """Test user registration for both client and vendor"""
        timestamp = datetime.now().strftime("%H%M%S")
        
        # Test client registration
        client_data = {
            "email": f"client_{timestamp}@test.com",
            "password": "TestPass123!",
            "full_name": "Test Client",
            "role": "client",
            "phone": "+225 01 23 45 67 89",
            "address": "123 Test Street, Abidjan"
        }
        
        try:
            response = requests.post(f"{self.api_url}/auth/register", json=client_data)
            if response.status_code == 200:
                self.test_user_client = response.json()
                self.log_test("Client Registration", True)
            else:
                self.log_test("Client Registration", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Client Registration", False, str(e))
            return False

        # Test vendor registration
        vendor_data = {
            "email": f"vendor_{timestamp}@test.com",
            "password": "TestPass123!",
            "full_name": "Test Vendor",
            "role": "vendor",
            "phone": "+225 01 23 45 67 90",
            "address": "456 Vendor Street, Abidjan"
        }
        
        try:
            response = requests.post(f"{self.api_url}/auth/register", json=vendor_data)
            if response.status_code == 200:
                self.test_user_vendor = response.json()
                self.log_test("Vendor Registration", True)
                return True
            else:
                self.log_test("Vendor Registration", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Vendor Registration", False, str(e))
            return False

    def test_user_login(self):
        """Test user login"""
        if not self.test_user_client:
            self.log_test("Client Login", False, "No client user to test")
            return False
            
        login_data = {
            "email": self.test_user_client["email"],
            "password": "TestPass123!"
        }
        
        try:
            response = requests.post(f"{self.api_url}/auth/login", json=login_data)
            success = response.status_code == 200 and "user" in response.json()
            self.log_test("Client Login", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Client Login", False, str(e))
            return False

    def test_user_profile(self):
        """Test user profile retrieval"""
        if not self.test_user_client:
            self.log_test("User Profile", False, "No client user to test")
            return False
            
        try:
            response = requests.get(f"{self.api_url}/users/profile?email={self.test_user_client['email']}")
            success = response.status_code == 200 and response.json().get("email") == self.test_user_client["email"]
            self.log_test("User Profile", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("User Profile", False, str(e))
            return False

    def test_product_creation(self):
        """Test product creation"""
        if not self.test_user_vendor:
            self.log_test("Product Creation", False, "No vendor user to test")
            return False
            
        product_data = {
            "name": "Test Product",
            "description": "A test product for delivery",
            "price": 25.99,
            "category": "commerce",
            "stock": 10,
            "vendor_id": self.test_user_vendor["id"],
            "image_url": "https://via.placeholder.com/300"
        }
        
        try:
            response = requests.post(f"{self.api_url}/products", json=product_data)
            if response.status_code == 200:
                product = response.json()
                self.test_product_id = product["id"]
                self.log_test("Product Creation", True)
                return True
            else:
                self.log_test("Product Creation", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Product Creation", False, str(e))
            return False

    def test_product_retrieval(self):
        """Test product retrieval"""
        try:
            # Test get all products
            response = requests.get(f"{self.api_url}/products")
            success = response.status_code == 200 and isinstance(response.json(), list)
            self.log_test("Get All Products", success, f"Status: {response.status_code}")
            
            # Test get products by category
            response = requests.get(f"{self.api_url}/products?category=commerce")
            success = response.status_code == 200 and isinstance(response.json(), list)
            self.log_test("Get Products by Category", success, f"Status: {response.status_code}")
            
            # Test get single product
            if self.test_product_id:
                response = requests.get(f"{self.api_url}/products/{self.test_product_id}")
                success = response.status_code == 200 and response.json().get("id") == self.test_product_id
                self.log_test("Get Single Product", success, f"Status: {response.status_code}")
                return True
            else:
                self.log_test("Get Single Product", False, "No product ID to test")
                return False
        except Exception as e:
            self.log_test("Product Retrieval", False, str(e))
            return False

    def test_order_creation(self):
        """Test order creation"""
        if not self.test_user_client:
            self.log_test("Order Creation", False, "No client user to test")
            return False
            
        order_data = {
            "order_type": "individual",
            "customer_email": self.test_user_client["email"],
            "customer_name": self.test_user_client["full_name"],
            "customer_phone": self.test_user_client["phone"],
            "pickup_address": "123 Pickup Street, Abidjan",
            "delivery_address": "456 Delivery Avenue, Abidjan",
            "payment_method": "cash_on_delivery",
            "total_amount": 15.50,
            "notes": "Test order for API testing",
            "items": []
        }
        
        try:
            response = requests.post(f"{self.api_url}/orders", json=order_data)
            if response.status_code == 200:
                order = response.json()
                self.test_order_id = order["id"]
                self.log_test("Order Creation", True)
                return True
            else:
                self.log_test("Order Creation", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Order Creation", False, str(e))
            return False

    def test_order_retrieval(self):
        """Test order retrieval"""
        if not self.test_user_client:
            self.log_test("Order Retrieval", False, "No client user to test")
            return False
            
        try:
            # Test get orders by customer email
            response = requests.get(f"{self.api_url}/orders?customer_email={self.test_user_client['email']}")
            success = response.status_code == 200 and isinstance(response.json(), list)
            self.log_test("Get Orders by Customer", success, f"Status: {response.status_code}")
            
            # Test get single order
            if self.test_order_id:
                response = requests.get(f"{self.api_url}/orders/{self.test_order_id}")
                success = response.status_code == 200 and response.json().get("id") == self.test_order_id
                self.log_test("Get Single Order", success, f"Status: {response.status_code}")
                return True
            else:
                self.log_test("Get Single Order", False, "No order ID to test")
                return False
        except Exception as e:
            self.log_test("Order Retrieval", False, str(e))
            return False

    def test_order_status_update(self):
        """Test order status update"""
        if not self.test_order_id:
            self.log_test("Order Status Update", False, "No order ID to test")
            return False
            
        try:
            response = requests.put(f"{self.api_url}/orders/{self.test_order_id}/status?status=confirmed")
            success = response.status_code == 200
            self.log_test("Order Status Update", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Order Status Update", False, str(e))
            return False

    def test_appointment_creation(self):
        """Test appointment creation"""
        if not self.test_user_client or not self.test_user_vendor:
            self.log_test("Appointment Creation", False, "Missing client or vendor user")
            return False
            
        appointment_date = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        appointment_data = {
            "customer_email": self.test_user_client["email"],
            "customer_name": self.test_user_client["full_name"],
            "customer_phone": self.test_user_client["phone"],
            "vendor_id": self.test_user_vendor["id"],
            "appointment_date": appointment_date,
            "service_type": "tailor",
            "notes": "Test appointment for API testing"
        }
        
        try:
            response = requests.post(f"{self.api_url}/appointments", json=appointment_data)
            if response.status_code == 200:
                appointment = response.json()
                self.test_appointment_id = appointment["id"]
                self.log_test("Appointment Creation", True)
                return True
            else:
                self.log_test("Appointment Creation", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Appointment Creation", False, str(e))
            return False

    def test_appointment_retrieval(self):
        """Test appointment retrieval"""
        if not self.test_user_client:
            self.log_test("Appointment Retrieval", False, "No client user to test")
            return False
            
        try:
            response = requests.get(f"{self.api_url}/appointments?customer_email={self.test_user_client['email']}")
            success = response.status_code == 200 and isinstance(response.json(), list)
            self.log_test("Get Appointments by Customer", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Appointment Retrieval", False, str(e))
            return False

    def test_notifications_retrieval(self):
        """Test notifications retrieval"""
        try:
            response = requests.get(f"{self.api_url}/notifications")
            success = response.status_code == 200 and isinstance(response.json(), list)
            self.log_test("Get Notifications", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.log_test("Notifications Retrieval", False, str(e))
            return False

    def test_payment_checkout_creation(self):
        """Test payment checkout session creation"""
        if not self.test_order_id:
            self.log_test("Payment Checkout Creation", False, "No order ID to test")
            return False
            
        checkout_data = {
            "host_url": self.base_url,
            "order_id": self.test_order_id,
            "amount": 25.99,
            "currency": "usd",
            "user_email": self.test_user_client["email"] if self.test_user_client else "test@example.com"
        }
        
        try:
            response = requests.post(f"{self.api_url}/payments/create-checkout", json=checkout_data)
            if response.status_code == 200:
                result = response.json()
                success = "url" in result and "session_id" in result
                self.log_test("Payment Checkout Creation", success)
                return success
            else:
                self.log_test("Payment Checkout Creation", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Payment Checkout Creation", False, str(e))
            return False

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Delivery App API Tests...")
        print(f"Testing against: {self.api_url}")
        print("=" * 50)
        
        # Test API connectivity
        if not self.test_api_root():
            print("❌ API is not accessible. Stopping tests.")
            return False
        
        # Test authentication
        self.test_user_registration()
        self.test_user_login()
        self.test_user_profile()
        
        # Test products
        self.test_product_creation()
        self.test_product_retrieval()
        
        # Test orders
        self.test_order_creation()
        self.test_order_retrieval()
        self.test_order_status_update()
        
        # Test appointments
        self.test_appointment_creation()
        self.test_appointment_retrieval()
        
        # Test notifications
        self.test_notifications_retrieval()
        
        # Test payments
        self.test_payment_checkout_creation()
        
        # Print summary
        print("=" * 50)
        print(f"📊 Tests completed: {self.tests_passed}/{self.tests_run} passed")
        
        if self.failed_tests:
            print("\n❌ Failed tests:")
            for failed in self.failed_tests:
                print(f"  - {failed['test']}: {failed['error']}")
        
        return len(self.failed_tests) == 0

def main():
    tester = DeliveryAppAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())