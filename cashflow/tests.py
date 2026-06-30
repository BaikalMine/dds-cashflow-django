from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from .forms import CashFlowRecordForm
from .models import Category, CashFlowRecord, OperationType, Status, Subcategory


class CashFlowFixturesMixin:
    @classmethod
    def setUpTestData(cls):
        cls.business, _ = Status.objects.get_or_create(name="Бизнес")
        cls.personal, _ = Status.objects.get_or_create(name="Личное")
        cls.income, _ = OperationType.objects.get_or_create(name="Пополнение")
        cls.expense, _ = OperationType.objects.get_or_create(name="Списание")
        cls.infrastructure, _ = Category.objects.get_or_create(
            name="Инфраструктура", operation_type=cls.expense
        )
        cls.marketing, _ = Category.objects.get_or_create(name="Маркетинг", operation_type=cls.expense)
        cls.sales, _ = Category.objects.get_or_create(name="Продажи", operation_type=cls.income)
        cls.vps, _ = Subcategory.objects.get_or_create(name="VPS", category=cls.infrastructure)
        cls.proxy, _ = Subcategory.objects.get_or_create(name="Proxy", category=cls.infrastructure)
        cls.avito, _ = Subcategory.objects.get_or_create(name="Avito", category=cls.marketing)
        cls.contracts, _ = Subcategory.objects.get_or_create(name="Договоры", category=cls.sales)


class ModelTests(CashFlowFixturesMixin, TestCase):
    def test_record_date_defaults_to_today_and_comment_is_optional(self):
        record = CashFlowRecord.objects.create(
            status=self.business,
            operation_type=self.expense,
            category=self.infrastructure,
            subcategory=self.vps,
            amount=Decimal("1000.00"),
        )

        self.assertEqual(record.date, timezone.localdate())
        self.assertEqual(record.comment, "")

    def test_record_rejects_category_from_another_type(self):
        record = CashFlowRecord(
            status=self.business,
            operation_type=self.income,
            category=self.infrastructure,
            subcategory=self.vps,
            amount=Decimal("1000.00"),
        )

        with self.assertRaises(ValidationError) as error:
            record.full_clean()

        self.assertIn("category", error.exception.message_dict)

    def test_record_rejects_subcategory_from_another_category(self):
        record = CashFlowRecord(
            status=self.business,
            operation_type=self.expense,
            category=self.infrastructure,
            subcategory=self.avito,
            amount=Decimal("1000.00"),
        )

        with self.assertRaises(ValidationError) as error:
            record.full_clean()

        self.assertIn("subcategory", error.exception.message_dict)


class CashFlowRecordFormTests(CashFlowFixturesMixin, TestCase):
    def test_form_filters_categories_by_selected_type(self):
        form = CashFlowRecordForm(data={"operation_type": self.expense.id})

        self.assertQuerySetEqual(
            form.fields["category"].queryset.order_by("name"),
            [self.infrastructure, self.marketing],
            transform=lambda item: item,
        )

    def test_form_filters_subcategories_by_selected_category(self):
        form = CashFlowRecordForm(data={"category": self.infrastructure.id})

        self.assertQuerySetEqual(
            form.fields["subcategory"].queryset.order_by("name"),
            [self.proxy, self.vps],
            transform=lambda item: item,
        )

    def test_form_requires_amount_type_category_and_subcategory(self):
        form = CashFlowRecordForm(
            data={
                "date": "2025-01-01",
                "status": self.business.id,
                "comment": "Без обязательных полей",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("amount", form.errors)
        self.assertIn("operation_type", form.errors)
        self.assertIn("category", form.errors)
        self.assertIn("subcategory", form.errors)

    def test_form_accepts_valid_record_with_optional_comment(self):
        form = CashFlowRecordForm(
            data={
                "date": "2025-01-01",
                "status": self.business.id,
                "operation_type": self.expense.id,
                "category": self.marketing.id,
                "subcategory": self.avito.id,
                "amount": "2500.50",
                "comment": "",
            }
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_form_rejects_invalid_dependency_pair(self):
        form = CashFlowRecordForm(
            data={
                "date": "2025-01-01",
                "status": self.business.id,
                "operation_type": self.income.id,
                "category": self.marketing.id,
                "subcategory": self.avito.id,
                "amount": "2500.50",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("category", form.errors)


class WebViewTests(CashFlowFixturesMixin, TestCase):
    def make_record(self, **overrides):
        values = {
            "date": date(2025, 1, 1),
            "status": self.business,
            "operation_type": self.expense,
            "category": self.marketing,
            "subcategory": self.avito,
            "amount": Decimal("1000.00"),
            "comment": "Farpost campaign",
        }
        values.update(overrides)
        return CashFlowRecord.objects.create(**values)

    def test_home_page_lists_records_and_filters_by_status_and_date(self):
        shown = self.make_record(comment="show this")
        self.make_record(
            date=date(2025, 2, 1),
            status=self.personal,
            comment="hide this",
        )

        response = self.client.get(
            reverse("cashflow:record_list"),
            {"status": self.business.id, "date_from": "2025-01-01", "date_to": "2025-01-31"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, shown.comment)
        self.assertNotContains(response, "hide this")

    def test_create_record_flow(self):
        response = self.client.post(
            reverse("cashflow:record_create"),
            {
                "date": "2025-01-01",
                "status": self.business.id,
                "operation_type": self.expense.id,
                "category": self.infrastructure.id,
                "subcategory": self.proxy.id,
                "amount": "1000.00",
                "comment": "Proxy payment",
            },
        )

        self.assertRedirects(response, reverse("cashflow:record_list"))
        self.assertTrue(CashFlowRecord.objects.filter(comment="Proxy payment").exists())

    def test_create_record_rejects_invalid_dependencies(self):
        response = self.client.post(
            reverse("cashflow:record_create"),
            {
                "date": "2025-01-01",
                "status": self.business.id,
                "operation_type": self.income.id,
                "category": self.marketing.id,
                "subcategory": self.avito.id,
                "amount": "1000.00",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Категория должна относиться к выбранному типу")
        self.assertEqual(CashFlowRecord.objects.count(), 0)

    def test_edit_record_flow(self):
        record = self.make_record()

        response = self.client.post(
            reverse("cashflow:record_update", args=[record.id]),
            {
                "date": "2025-01-02",
                "status": self.personal.id,
                "operation_type": self.expense.id,
                "category": self.infrastructure.id,
                "subcategory": self.vps.id,
                "amount": "1500.00",
                "comment": "Updated VPS",
            },
        )

        self.assertRedirects(response, reverse("cashflow:record_list"))
        record.refresh_from_db()
        self.assertEqual(record.comment, "Updated VPS")
        self.assertEqual(record.amount, Decimal("1500.00"))

    def test_delete_record_flow(self):
        record = self.make_record()

        response = self.client.post(reverse("cashflow:record_delete", args=[record.id]))

        self.assertRedirects(response, reverse("cashflow:record_list"))
        self.assertFalse(CashFlowRecord.objects.filter(id=record.id).exists())

    def test_dictionary_status_create_update_delete_flow(self):
        create_response = self.client.post(
            reverse("cashflow:dictionary_create", args=["statuses"]),
            {"name": "Проект"},
        )
        self.assertRedirects(create_response, reverse("cashflow:dictionary_list", args=["statuses"]))
        status = Status.objects.get(name="Проект")

        update_response = self.client.post(
            reverse("cashflow:dictionary_update", args=["statuses", status.id]),
            {"name": "Налоги"},
        )
        self.assertRedirects(update_response, reverse("cashflow:dictionary_list", args=["statuses"]))
        status.refresh_from_db()
        self.assertEqual(status.name, "Налоги")

        delete_response = self.client.post(reverse("cashflow:dictionary_delete", args=["statuses", status.id]))
        self.assertRedirects(delete_response, reverse("cashflow:dictionary_list", args=["statuses"]))
        self.assertFalse(Status.objects.filter(id=status.id).exists())

    def test_ajax_dependency_endpoints(self):
        categories_response = self.client.get(reverse("cashflow:ajax_categories"), {"type": self.expense.id})
        subcategories_response = self.client.get(
            reverse("cashflow:ajax_subcategories"), {"category": self.infrastructure.id}
        )

        self.assertEqual(categories_response.status_code, 200)
        self.assertEqual(
            [item["name"] for item in categories_response.json()["results"]],
            ["Инфраструктура", "Маркетинг"],
        )
        self.assertEqual(subcategories_response.status_code, 200)
        self.assertEqual([item["name"] for item in subcategories_response.json()["results"]], ["Proxy", "VPS"])


class APITests(CashFlowFixturesMixin, TestCase):
    def setUp(self):
        self.api = APIClient()

    def test_api_creates_valid_record(self):
        response = self.api.post(
            "/api/records/",
            {
                "date": "2025-01-01",
                "status": self.business.id,
                "operation_type": self.expense.id,
                "category": self.marketing.id,
                "subcategory": self.avito.id,
                "amount": "3000.00",
                "comment": "Avito placement",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        self.assertTrue(CashFlowRecord.objects.filter(comment="Avito placement").exists())

    def test_api_rejects_invalid_dependencies(self):
        response = self.api.post(
            "/api/records/",
            {
                "date": "2025-01-01",
                "status": self.business.id,
                "operation_type": self.income.id,
                "category": self.marketing.id,
                "subcategory": self.avito.id,
                "amount": "3000.00",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("category", response.data)
