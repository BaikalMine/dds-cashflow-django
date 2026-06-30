from django import forms
from django.db.models import Q

from .models import Category, CashFlowRecord, OperationType, Status, Subcategory


class BaseBootstrapForm(forms.ModelForm):
    def _apply_widget_classes(self):
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            else:
                field.widget.attrs.setdefault("class", "form-control")
            field.widget.attrs.setdefault("data-field", field_name)


class CashFlowRecordForm(BaseBootstrapForm):
    class Meta:
        model = CashFlowRecord
        fields = ["date", "status", "operation_type", "category", "subcategory", "amount", "comment"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "amount": forms.NumberInput(attrs={"min": "0.01", "step": "0.01"}),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].queryset = Category.objects.none()
        self.fields["subcategory"].queryset = Subcategory.objects.none()

        operation_type_id = self._selected_id("operation_type")
        category_id = self._selected_id("category")
        subcategory_id = self._selected_id("subcategory")

        if operation_type_id:
            category_filter = Q(operation_type_id=operation_type_id)
            if category_id:
                category_filter |= Q(pk=category_id)
            self.fields["category"].queryset = Category.objects.filter(category_filter).order_by("name")
        elif self.instance.pk and self.instance.operation_type_id:
            self.fields["category"].queryset = Category.objects.filter(
                operation_type_id=self.instance.operation_type_id
            ).order_by("name")
        else:
            self.fields["category"].queryset = Category.objects.all().order_by("name")

        if category_id:
            subcategory_filter = Q(category_id=category_id)
            if subcategory_id:
                subcategory_filter |= Q(pk=subcategory_id)
            self.fields["subcategory"].queryset = Subcategory.objects.filter(subcategory_filter).order_by("name")
        elif self.instance.pk and self.instance.category_id:
            self.fields["subcategory"].queryset = Subcategory.objects.filter(category_id=self.instance.category_id).order_by(
                "name"
            )
        else:
            self.fields["subcategory"].queryset = Subcategory.objects.all().order_by("name")

        self.fields["operation_type"].label = "Тип"
        self.fields["amount"].required = True
        self._apply_widget_classes()

    def _selected_id(self, field_name):
        value = self.data.get(field_name) or self.initial.get(field_name)
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    def clean(self):
        cleaned_data = super().clean()
        operation_type = cleaned_data.get("operation_type")
        category = cleaned_data.get("category")
        subcategory = cleaned_data.get("subcategory")

        if operation_type and category and category.operation_type_id != operation_type.id:
            self.add_error("category", "Категория должна относиться к выбранному типу")
        if category and subcategory and subcategory.category_id != category.id:
            self.add_error("subcategory", "Подкатегория должна относиться к выбранной категории")
        return cleaned_data


class StatusForm(BaseBootstrapForm):
    class Meta:
        model = Status
        fields = ["name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_widget_classes()


class OperationTypeForm(BaseBootstrapForm):
    class Meta:
        model = OperationType
        fields = ["name"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_widget_classes()


class CategoryForm(BaseBootstrapForm):
    class Meta:
        model = Category
        fields = ["name", "operation_type"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_widget_classes()


class SubcategoryForm(BaseBootstrapForm):
    class Meta:
        model = Subcategory
        fields = ["name", "category"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_widget_classes()
