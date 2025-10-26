from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'num1', 'num2', 'operation', 'result']

    def validate(self, data):
        """
        Check that num1 and num2 are present.
        """
        if 'num1' not in data or 'num2' not in data:
            raise serializers.ValidationError("Both num1 and num2 are required.")

        operation = data.get('operation')
        if operation == 'divide' and data.get('num2') == 0:
            raise serializers.ValidationError("Cannot divide by zero.")

        return data

    def create(self, validated_data):
        num1 = validated_data['num1']
        num2 = validated_data['num2']
        operation = validated_data['operation']

        if operation == 'add':
            result = num1 + num2
        elif operation == 'subtract':
            result = num1 - num2
        elif operation == 'multiply':
            result = num1 * num2
        elif operation == 'divide':
            result = num1 / num2
        else:
            raise serializers.ValidationError("Invalid operation.")

        validated_data['result'] = result
        return Calculation.objects.create(**validated_data)