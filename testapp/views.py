from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework import permissions


class CalculationAPIView(APIView):
    """
    API endpoint that allows calculations to be viewed or created.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        """
        List all calculations.
        """
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

    def post(self, request):
        """
        Create a new calculation.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CalculationDetailAPIView(APIView):
    """
    API endpoint that allows calculations to be viewed, updated or deleted.
    """
    permission_classes = [permissions.AllowAny]

    def get_object(self, pk):
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            raise status.HTTP_404_NOT_FOUND

    def get(self, request, pk):
        calculation = self.get_object(pk)
        serializer = CalculationSerializer(calculation)
        return Response(serializer.data)

    def put(self, request, pk):
        calculation = self.get_object(pk)
        serializer = CalculationSerializer(calculation, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        calculation = self.get_object(pk)
        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)