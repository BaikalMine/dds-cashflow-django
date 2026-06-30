from django.db import migrations


def seed_dictionaries(apps, schema_editor):
    Status = apps.get_model("cashflow", "Status")
    OperationType = apps.get_model("cashflow", "OperationType")
    Category = apps.get_model("cashflow", "Category")
    Subcategory = apps.get_model("cashflow", "Subcategory")

    for name in ["Бизнес", "Личное", "Налог"]:
        Status.objects.get_or_create(name=name)

    income, _ = OperationType.objects.get_or_create(name="Пополнение")
    expense, _ = OperationType.objects.get_or_create(name="Списание")

    infrastructure, _ = Category.objects.get_or_create(name="Инфраструктура", operation_type=expense)
    marketing, _ = Category.objects.get_or_create(name="Маркетинг", operation_type=expense)
    sales, _ = Category.objects.get_or_create(name="Продажи", operation_type=income)

    for name in ["VPS", "Proxy"]:
        Subcategory.objects.get_or_create(name=name, category=infrastructure)
    for name in ["Farpost", "Avito"]:
        Subcategory.objects.get_or_create(name=name, category=marketing)
    Subcategory.objects.get_or_create(name="Договоры", category=sales)


class Migration(migrations.Migration):
    dependencies = [
        ("cashflow", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_dictionaries, migrations.RunPython.noop),
    ]
