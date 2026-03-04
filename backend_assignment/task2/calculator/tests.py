from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer


class RegisterSerializerTest(APITestCase):

    # Valid data

    def test_valid_registration(self):
        data = {"username": "john", "password": "John@123", "confirm_password": "John@123"}
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    # Password validation

    def test_password_too_short(self):
        data = {"username": "john", "password": "J@1", "confirm_password": "J@1"}
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)

    def test_password_too_long(self):
        # 21 characters — exceeds max_length of 20
        data = {"username": "john", "password": "John@1234567890123456", "confirm_password": "John@1234567890123456"}
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)

    def test_password_no_number(self):
        data = {"username": "john", "password": "John@abc", "confirm_password": "John@abc"}
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)

    def test_password_no_letter(self):
        data = {"username": "john", "password": "1234@567", "confirm_password": "1234@567"}
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)

    def test_password_no_special_character(self):
        data = {"username": "john", "password": "John1234", "confirm_password": "John1234"}
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)

    def test_password_mismatch(self):
        data = {"username": "john", "password": "John@123", "confirm_password": "Wrong@123"}
        serializer = RegisterSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("confirm_password", serializer.errors)

    # User creation

    def test_creates_user_in_db(self):
        data = {"username": "john", "password": "John@123", "confirm_password": "John@123"}
        serializer = RegisterSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(user.username, "john")

    def test_password_is_hashed(self):
        data = {"username": "john", "password": "John@123", "confirm_password": "John@123"}
        serializer = RegisterSerializer(data=data)
        serializer.is_valid()
        user = serializer.save()
        self.assertNotEqual(user.password, "John@123")

    def test_confirm_password_not_saved(self):
        data = {"username": "john", "password": "John@123", "confirm_password": "John@123"}
        serializer = RegisterSerializer(data=data)
        serializer.is_valid()
        user = serializer.save()
        self.assertFalse(hasattr(user, "confirm_password"))


class AuthAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="john", password="John@123")
        tokens = RefreshToken.for_user(self.user)
        self.refresh = str(tokens)
        self.access = str(tokens.access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

    # Register

    def test_register_success(self):
        data = {"username": "jane", "password": "Jane@123", "confirm_password": "Jane@123"}
        res = self.client.post("/api/register/", data, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["message"], "User registered successfully.")

    def test_register_duplicate_username(self):
        data = {"username": "john", "password": "John@123", "confirm_password": "John@123"}
        res = self.client.post("/api/register/", data, format="json")
        self.assertEqual(res.status_code, 400)

    # Login

    def test_login_success(self):
        res = self.client.post("/api/login/", {"username": "john", "password": "John@123"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_login_wrong_password(self):
        res = self.client.post("/api/login/", {"username": "john", "password": "Wrong@123"}, format="json")
        self.assertEqual(res.status_code, 401)

    def test_login_missing_fields(self):
        res = self.client.post("/api/login/", {}, format="json")
        self.assertEqual(res.status_code, 400)

    # Logout

    def test_logout_success(self):
        res = self.client.post("/api/logout/", {"refresh": self.refresh}, format="json")
        self.assertEqual(res.status_code, 200)

    def test_logout_invalid_token(self):
        res = self.client.post("/api/logout/", {"refresh": "invalidtoken"}, format="json")
        self.assertEqual(res.status_code, 400)

    def test_logout_requires_authentication(self):
        self.client.credentials()
        res = self.client.post("/api/logout/", {"refresh": self.refresh}, format="json")
        self.assertEqual(res.status_code, 401)


class ArithmeticTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="john", password="John@123")
        tokens = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens.access_token}")

    # Auth protection

    def test_no_token_returns_401(self):
        self.client.credentials()
        res = self.client.get("/api/add/?a=10&b=5")
        self.assertEqual(res.status_code, 401)

    # Addition

    def test_add(self):
        res = self.client.get("/api/add/?a=10&b=5")
        self.assertEqual(res.data["result"], 15.0)

    def test_add_negative_numbers(self):
        res = self.client.get("/api/add/?a=-4&b=-6")
        self.assertEqual(res.data["result"], -10.0)

    def test_add_decimal_numbers(self):
        res = self.client.get("/api/add/?a=1.5&b=2.5")
        self.assertEqual(res.data["result"], 4.0)

    # Subtraction

    def test_subtract(self):
        res = self.client.get("/api/subtract/?a=10&b=3")
        self.assertEqual(res.data["result"], 7.0)

    def test_subtract_result_negative(self):
        res = self.client.get("/api/subtract/?a=3&b=10")
        self.assertEqual(res.data["result"], -7.0)

    # Multiplication

    def test_multiply(self):
        res = self.client.get("/api/multiply/?a=4&b=5")
        self.assertEqual(res.data["result"], 20.0)

    def test_multiply_by_zero(self):
        res = self.client.get("/api/multiply/?a=99&b=0")
        self.assertEqual(res.data["result"], 0.0)

    # Division

    def test_divide(self):
        res = self.client.get("/api/divide/?a=10&b=4")
        self.assertEqual(res.data["result"], 2.5)

    def test_divide_by_zero(self):
        res = self.client.get("/api/divide/?a=10&b=0")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data["error"], "Cannot divide by zero.")

    # Invalid input

    def test_invalid_input_text(self):
        res = self.client.get("/api/add/?a=abc&b=5")
        self.assertEqual(res.status_code, 400)

    def test_missing_param(self):
        res = self.client.get("/api/add/?a=10")
        self.assertEqual(res.status_code, 400)