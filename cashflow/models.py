from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class NamedModel(models.Model):
    name = models.CharField("Название", max_length=120, unique=True)

    class Meta:
        abstract = True
        ordering = ["name"]

    def __str__(self):
        return self.name


class Status(NamedModel):
    class Meta(NamedModel.Meta):
        verbose_name = "Статус"
        verbose_name_plural = "Статусы"


class OperationType(NamedModel):
    class Meta(NamedModel.Meta):
        verbose_name = "Тип операции"
        verbose_name_plural = "Типы операций"


class Category(models.Model):
    name = models.CharField("Название", max_length=120)
    operation_type = models.ForeignKey(
        OperationType,
        verbose_name="Тип",
        related_name="categories",
        on_delete=models.PROTECT,
    )

    class Meta:
        ordering = ["name"]
        unique_together = [("name", "operation_type")]
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return f"{self.name} ({self.operation_type})"


class Subcategory(models.Model):
    name = models.CharField("Название", max_length=120)
    category = models.ForeignKey(
        Category,
        verbose_name="Категория",
        related_name="subcategories",
        on_delete=models.PROTECT,
    )

    class Meta:
        ordering = ["name"]
        unique_together = [("name", "category")]
        verbose_name = "Подкатегория"
        verbose_name_plural = "Подкатегории"

    def __str__(self):
        return f"{self.name} ({self.category.name})"


class CashFlowRecord(models.Model):
    date = models.DateField("Дата", default=timezone.localdate)
    status = models.ForeignKey(
        Status,
        verbose_name="Статус",
        related_name="records",
        on_delete=models.PROTECT,
    )
    operation_type = models.ForeignKey(
        OperationType,
        verbose_name="Тип",
        related_name="records",
        on_delete=models.PROTECT,
    )
    category = models.ForeignKey(
        Category,
        verbose_name="Категория",
        related_name="records",
        on_delete=models.PROTECT,
    )
    subcategory = models.ForeignKey(
        Subcategory,
        verbose_name="Подкатегория",
        related_name="records",
        on_delete=models.PROTECT,
    )
    amount = models.DecimalField(
        "Сумма, руб.",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    comment = models.TextField("Комментарий", blank=True)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name = "Запись ДДС"
        verbose_name_plural = "Записи ДДС"

    def __str__(self):
        return f"{self.date:%d.%m.%Y}: {self.operation_type} {self.amount} руб."

    def clean(self):
        errors = {}
        if self.category_id and self.operation_type_id and self.category.operation_type_id != self.operation_type_id:
            errors["category"] = "Категория должна относиться к выбранному типу"
        if self.subcategory_id and self.category_id and self.subcategory.category_id != self.category_id:
            errors["subcategory"] = "Подкатегория должна относиться к выбранной категории"
        if errors:
            raise ValidationError(errors)
