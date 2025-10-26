from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate the client

    def test_calculation_list_get_endpoint(self):
        """Test GET requests to the calculation list endpoint."""
        url = reverse('calculation-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_calculation_create_post_endpoint_valid_data(self):
        """Test POST requests to create a new calculation with valid data."""
        url = reverse('calculation-list')
        data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.0)

    def test_calculation_create_post_endpoint_invalid_data(self):
        """Test POST requests to create a new calculation with invalid data (missing fields)."""
        url = reverse('calculation-list')
        data = {
            'operation': 'add'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculation_detail_get_endpoint(self):
        """Test GET requests to retrieve a specific calculation detail."""
        calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='add',
            result=15.0
        )
        url = reverse('calculation-detail', args=[calculation.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.0)
        self.assertEqual(response.data['num2'], 5.0)
        self.assertEqual(response.data['operation'], 'add')
        self.assertEqual(response.data['result'], 15.0)

    def test_calculation_detail_get_endpoint_not_found(self):
        """Test GET requests to retrieve a non-existent calculation detail."""
        url = reverse('calculation-detail', args=[999])  # Non-existent PK
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_calculation_detail_put_endpoint_valid_data(self):
        """Test PUT requests to update a calculation with valid data."""
        calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='add',
            result=15.0
        )
        url = reverse('calculation-detail', args=[calculation.pk])
        data = {
            'num1': 20.0,
            'num2': 10.0,
            'operation': 'subtract'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        calculation.refresh_from_db()
        self.assertEqual(calculation.num1, 20.0)
        self.assertEqual(calculation.num2, 10.0)
        self.assertEqual(calculation.operation, 'subtract')
        self.assertEqual(calculation.result, 10.0)  # Result updated based on new operation

    def test_calculation_detail_put_endpoint_invalid_data(self):
        """Test PUT requests to update a calculation with invalid data (missing fields)."""
        calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='add',
            result=15.0
        )
        url = reverse('calculation-detail', args=[calculation.pk])
        data = {
            'operation': 'add'
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        calculation.refresh_from_db()
        self.assertEqual(calculation.num1, 10.0)  # Ensure data didn't change
        self.assertEqual(calculation.num2, 5.0)  # Ensure data didn't change
        self.assertEqual(calculation.operation, 'add')  # Ensure data didn't change
        self.assertEqual(calculation.result, 15.0) # Ensure data didn't change

    def test_calculation_detail_delete_endpoint(self):
        """Test DELETE requests to delete a calculation."""
        calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='add',
            result=15.0
        )
        url = reverse('calculation-detail', args=[calculation.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_addition_positive_numbers(self):
        """FR-ADD-POS-001: Successfully add two positive floating-point numbers"""
        url = reverse('calculation-list')
        data = {'num1': 5.75, 'num2': 3.25, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 9.0)
        self.assertIsInstance(response.data['result'], float)

    def test_addition_mixed_positive_negative(self):
        """FR-ADD-POS-002: Perform addition with mixed positive and negative floating-point numbers"""
        url = reverse('calculation-list')
        data = {'num1': 10.5, 'num2': -4.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 6.5)
        self.assertIsInstance(response.data['result'], float)

    def test_addition_reject_non_numeric(self):
        """FR-ADD-NEG-001: Reject non-numeric input for floating-point addition"""
        url = reverse('calculation-list')
        data = {'num1': "abc", 'num2': 1.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_addition_reject_missing_parameter(self):
        """FR-ADD-NEG-002: Reject requests with missing required input parameters"""
        url = reverse('calculation-list')
        data = {'num1': 5.0, 'operation': 'add'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(response.data['non_field_errors'][0], "Both num1 and num2 are required.")

    def test_subtraction_positive_numbers(self):
        """P-SUB-001: Perform standard floating-point subtraction"""
        url = reverse('calculation-list')
        data = {'num1': 10.5, 'num2': 3.2, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.3)

    def test_subtraction_negative_and_zero(self):
        """P-SUB-002: Perform subtraction with negative numbers and zero operands"""
        url = reverse('calculation-list')
        data1 = {'num1': -5.0, 'num2': 0.0, 'operation': 'subtract'}
        response1 = self.client.post(url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response1.data['result'], -5.0)

        data2 = {'num1': 2.7, 'num2': -1.3, 'operation': 'subtract'}
        response2 = self.client.post(url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.data['result'], 4.0)

    def test_subtraction_reject_non_numeric(self):
        """N-SUB-001: Reject non-numeric operand types"""
        url = reverse('calculation-list')
        data = {'num1': "abc", 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

    def test_subtraction_reject_missing_parameter(self):
        """N-SUB-002: Reject requests with missing required operands"""
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'operation': 'subtract'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(response.data['non_field_errors'][0], "Both num1 and num2 are required.")

    def test_multiplication_positive_numbers(self):
        """P001: Successfully multiply two positive floating-point numbers"""
        url = reverse('calculation-list')
        data = {'num1': 5.5, 'num2': 2.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 11.0)

    def test_multiplication_negative_by_zero(self):
        """P002: Successfully multiply a negative floating-point number by zero"""
        url = reverse('calculation-list')
        data = {'num1': -7.25, 'num2': 0.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_multiplication_reject_non_numeric(self):
        """N001: Reject request with non-floating-point operand type"""
        url = reverse('calculation-list')
        data = {'num1': 5.5, 'num2': "invalid_string", 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_multiplication_reject_missing_parameter(self):
        """N002: Reject request with a missing required operand"""
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'operation': 'multiply'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(response.data['non_field_errors'][0], "Both num1 and num2 are required.")

    def test_division_positive_numbers(self):
        """FR_DIV_POS_001: Perform standard floating-point division"""
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_division_negative_and_decimal(self):
        """FR_DIV_POS_002: Perform floating-point division with negative and decimal inputs"""
        url = reverse('calculation-list')
        data = {'num1': -7.5, 'num2': 2.5, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -3.0)

    def test_division_reject_divide_by_zero(self):
        """FR_DIV_NEG_001: Reject division by zero"""
        url = reverse('calculation-list')
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)
        self.assertEqual(response.data['non_field_errors'][0], "Cannot divide by zero.")

    def test_division_reject_non_numeric(self):
        """FR_DIV_NEG_002: Reject non-numeric input for division operands"""
        url = reverse('calculation-list')
        data = {'num1': "invalid_num", 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)