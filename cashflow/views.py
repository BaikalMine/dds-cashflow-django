from django.contrib import messages
from django.db.models import ProtectedError
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import CashFlowRecordForm, CategoryForm, OperationTypeForm, StatusForm, SubcategoryForm
from .models import Category, CashFlowRecord, OperationType, Status, Subcategory


DICTIONARIES = {
    "statuses": {
        "title": "Статусы",
        "model": Status,
        "form": StatusForm,
        "columns": ["Название"],
    },
    "types": {
        "title": "Типы",
        "model": OperationType,
        "form": OperationTypeForm,
        "columns": ["Название"],
    },
    "categories": {
        "title": "Категории",
        "model": Category,
        "form": CategoryForm,
        "columns": ["Название", "Тип"],
    },
    "subcategories": {
        "title": "Подкатегории",
        "model": Subcategory,
        "form": SubcategoryForm,
        "columns": ["Название", "Категория"],
    },
}


def record_list(request):
    records = CashFlowRecord.objects.select_related("status", "operation_type", "category", "subcategory")
    filters = request.GET

    date_from = filters.get("date_from")
    date_to = filters.get("date_to")
    status = filters.get("status")
    operation_type = filters.get("operation_type")
    category = filters.get("category")
    subcategory = filters.get("subcategory")

    if date_from:
        records = records.filter(date__gte=date_from)
    if date_to:
        records = records.filter(date__lte=date_to)
    if status:
        records = records.filter(status_id=status)
    if operation_type:
        records = records.filter(operation_type_id=operation_type)
    if category:
        records = records.filter(category_id=category)
    if subcategory:
        records = records.filter(subcategory_id=subcategory)

    context = {
        "records": records,
        "statuses": Status.objects.all(),
        "operation_types": OperationType.objects.all(),
        "categories": Category.objects.select_related("operation_type").all(),
        "subcategories": Subcategory.objects.select_related("category").all(),
        "filters": filters,
    }
    return render(request, "cashflow/record_list.html", context)


def record_create(request):
    if request.method == "POST":
        form = CashFlowRecordForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Запись ДДС создана.")
            return redirect("cashflow:record_list")
    else:
        form = CashFlowRecordForm()
    return render(request, "cashflow/record_form.html", {"form": form, "title": "Создать запись"})


def record_update(request, pk):
    record = get_object_or_404(CashFlowRecord, pk=pk)
    if request.method == "POST":
        form = CashFlowRecordForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, "Запись ДДС обновлена.")
            return redirect("cashflow:record_list")
    else:
        form = CashFlowRecordForm(instance=record)
    return render(request, "cashflow/record_form.html", {"form": form, "title": "Редактировать запись"})


def record_delete(request, pk):
    record = get_object_or_404(CashFlowRecord, pk=pk)
    if request.method == "POST":
        record.delete()
        messages.success(request, "Запись ДДС удалена.")
        return redirect("cashflow:record_list")
    return render(request, "cashflow/confirm_delete.html", {"object": record, "cancel_url": reverse("cashflow:record_list")})


def dictionary_index(request):
    return render(request, "cashflow/dictionary_index.html", {"dictionaries": DICTIONARIES})


def dictionary_config(kind):
    try:
        return DICTIONARIES[kind]
    except KeyError as exc:
        raise Http404("Справочник не найден") from exc


def dictionary_list(request, kind):
    config = dictionary_config(kind)
    objects = config["model"].objects.all()
    return render(
        request,
        "cashflow/dictionary_list.html",
        {"kind": kind, "config": config, "objects": objects},
    )


def dictionary_create(request, kind):
    config = dictionary_config(kind)
    form_class = config["form"]
    if request.method == "POST":
        form = form_class(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Элемент справочника создан.")
            return redirect("cashflow:dictionary_list", kind=kind)
    else:
        form = form_class()
    return render(
        request,
        "cashflow/dictionary_form.html",
        {"kind": kind, "config": config, "form": form, "title": f"Добавить: {config['title']}"},
    )


def dictionary_update(request, kind, pk):
    config = dictionary_config(kind)
    instance = get_object_or_404(config["model"], pk=pk)
    form_class = config["form"]
    if request.method == "POST":
        form = form_class(request.POST, instance=instance)
        if form.is_valid():
            form.save()
            messages.success(request, "Элемент справочника обновлен.")
            return redirect("cashflow:dictionary_list", kind=kind)
    else:
        form = form_class(instance=instance)
    return render(
        request,
        "cashflow/dictionary_form.html",
        {"kind": kind, "config": config, "form": form, "title": f"Редактировать: {config['title']}"},
    )


def dictionary_delete(request, kind, pk):
    config = dictionary_config(kind)
    instance = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        try:
            instance.delete()
        except ProtectedError:
            messages.error(request, "Нельзя удалить элемент, который используется в записях или зависимостях.")
        else:
            messages.success(request, "Элемент справочника удален.")
        return redirect("cashflow:dictionary_list", kind=kind)
    return render(
        request,
        "cashflow/confirm_delete.html",
        {"object": instance, "cancel_url": reverse("cashflow:dictionary_list", kwargs={"kind": kind})},
    )


def ajax_categories(request):
    operation_type_id = request.GET.get("type") or request.GET.get("operation_type")
    categories = Category.objects.filter(operation_type_id=operation_type_id).order_by("name") if operation_type_id else []
    return JsonResponse({"results": [{"id": item.id, "name": item.name} for item in categories]})


def ajax_subcategories(request):
    category_id = request.GET.get("category")
    subcategories = Subcategory.objects.filter(category_id=category_id).order_by("name") if category_id else []
    return JsonResponse({"results": [{"id": item.id, "name": item.name} for item in subcategories]})
