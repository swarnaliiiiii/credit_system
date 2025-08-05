from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from credit_system.serializers.cutomer import CustReg

class CustRegView(APIView):
    def post(self, request):
        #  Receive registration request
        serializer = CustReg(data=request.data)
        if serializer.is_valid():
            # Data is valid, saving new customer
            serializer.save()
            # Registration successful
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        # Invalid data, return errors
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)