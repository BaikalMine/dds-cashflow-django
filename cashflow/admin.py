from django.contrib import admin

from .models import Category, CashFlowRecord, OperationType, Status, Subcategory


@admin.register(Status, OperationType)
class NamedAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    list_display = ["name"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    list_display = ["name", "operation_type"]
    list_filter = ["operation_type"]


@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    search_fields = ["name"]
    list_display = ["name", "category"]
    list_filter = ["category"]


@admin.register(CashFlowRecord)
class CashFlowRecordAdmin(admin.ModelAdmin):
    list_display = ["date", "status", "operation_type", "category", "subcategory", "amount", "comment"]
    list_filter = ["date", "status", "operation_type", "category", "subcategory"]
    search_fields = ["comment"]
    date_hierarchy = "date"
