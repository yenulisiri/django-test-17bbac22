from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_serializer_valid_data(self):
        """Test serializer with valid data."""
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.0)

    def test_calculation_serializer_invalid_data_missing_fields(self):
        """Test serializer with invalid data (missing num1 or num2)."""
        data = {
            'operation': 'add'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Both num1 and num2 are required.")

    def test_calculation_serializer_invalid_data_divide_by_zero(self):
        """Test serializer with invalid data (divide by zero)."""
        data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': 'divide'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Cannot divide by zero.")

    def test_calculation_serializer_invalid_operation(self):
        """Test serializer with invalid operation."""
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'invalid'
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], "Invalid operation.")

    def test_calculation_serializer_create_addition(self):
        """Test serializer create method with addition."""
        data = {'num1': 5.75, 'num2': 3.25, 'operation': 'add'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 9.0)

    def test_calculation_serializer_create_subtraction(self):
        """Test serializer create method with subtraction."""
        data = {'num1': 10.5, 'num2': 3.2, 'operation': 'subtract'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 7.3)

    def test_calculation_serializer_create_multiplication(self):
        """Test serializer create method with multiplication."""
        data = {'num1': 5.5, 'num2': 2.0, 'operation': 'multiply'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 11.0)

    def test_calculation_serializer_create_division(self):
        """Test serializer create method with division."""
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 5.0)

    def test_calculation_serializer_create_negative_division(self):
        """Test serializer create method with negative division inputs."""
        data = {'num1': -7.5, 'num2': 2.5, 'operation': 'divide'}
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, -3.0)