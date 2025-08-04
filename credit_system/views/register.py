from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from credit_system.serializers.cutomer import CustReg

class CustRegView(APIView):
    def post(self, request):
        serializer = CustReg(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)