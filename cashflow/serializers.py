from rest_framework import serializers

from .models import Category, CashFlowRecord, OperationType, Status, Subcategory


class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Status
        fields = ["id", "name"]


class OperationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = OperationType
        fields = ["id", "name"]


class CategorySerializer(serializers.ModelSerializer):
    operation_type_name = serializers.CharField(source="operation_type.name", read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "operation_type", "operation_type_name"]


class SubcategorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Subcategory
        fields = ["id", "name", "category", "category_name"]


class CashFlowRecordSerializer(serializers.ModelSerializer):
    status_name = serializers.CharField(source="status.name", read_only=True)
    operation_type_name = serializers.CharField(source="operation_type.name", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    subcategory_name = serializers.CharField(source="subcategory.name", read_only=True)

    class Meta:
        model = CashFlowRecord
        fields = [
            "id",
            "date",
            "status",
            "status_name",
            "operation_type",
            "operation_type_name",
            "category",
            "category_name",
            "subcategory",
            "subcategory_name",
            "amount",
            "comment",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate(self, attrs):
        operation_type = attrs.get("operation_type") or getattr(self.instance, "operation_type", None)
        category = attrs.get("category") or getattr(self.instance, "category", None)
        subcategory = attrs.get("subcategory") or getattr(self.instance, "subcategory", None)

        errors = {}
        if operation_type and category and category.operation_type_id != operation_type.id:
            errors["category"] = ["Категория должна относиться к выбранному типу"]
        if category and subcategory and subcategory.category_id != category.id:
            errors["subcategory"] = ["Подкатегория должна относиться к выбранной категории"]
        if errors:
            raise serializers.ValidationError(errors)
        return attrs
