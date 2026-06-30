from rest_framework import viewsets

from .models import Category, CashFlowRecord, OperationType, Status, Subcategory
from .serializers import (
    CashFlowRecordSerializer,
    CategorySerializer,
    OperationTypeSerializer,
    StatusSerializer,
    SubcategorySerializer,
)


class StatusViewSet(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer


class OperationTypeViewSet(viewsets.ModelViewSet):
    queryset = OperationType.objects.all()
    serializer_class = OperationTypeSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.select_related("operation_type").all()
    serializer_class = CategorySerializer


class SubcategoryViewSet(viewsets.ModelViewSet):
    queryset = Subcategory.objects.select_related("category", "category__operation_type").all()
    serializer_class = SubcategorySerializer


class CashFlowRecordViewSet(viewsets.ModelViewSet):
    queryset = CashFlowRecord.objects.select_related(
        "status", "operation_type", "category", "subcategory"
    ).all()
    serializer_class = CashFlowRecordSerializer
