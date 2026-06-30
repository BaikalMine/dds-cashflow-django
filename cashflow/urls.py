from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views
from .api import (
    CashFlowRecordViewSet,
    CategoryViewSet,
    OperationTypeViewSet,
    StatusViewSet,
    SubcategoryViewSet,
)

app_name = "cashflow"

router = DefaultRouter()
router.register("statuses", StatusViewSet, basename="api-statuses")
router.register("operation-types", OperationTypeViewSet, basename="api-operation-types")
router.register("categories", CategoryViewSet, basename="api-categories")
router.register("subcategories", SubcategoryViewSet, basename="api-subcategories")
router.register("records", CashFlowRecordViewSet, basename="api-records")

urlpatterns = [
    path("", views.record_list, name="record_list"),
    path("records/create/", views.record_create, name="record_create"),
    path("records/<int:pk>/edit/", views.record_update, name="record_update"),
    path("records/<int:pk>/delete/", views.record_delete, name="record_delete"),
    path("dictionaries/", views.dictionary_index, name="dictionary_index"),
    path("dictionaries/<slug:kind>/", views.dictionary_list, name="dictionary_list"),
    path("dictionaries/<slug:kind>/create/", views.dictionary_create, name="dictionary_create"),
    path("dictionaries/<slug:kind>/<int:pk>/edit/", views.dictionary_update, name="dictionary_update"),
    path("dictionaries/<slug:kind>/<int:pk>/delete/", views.dictionary_delete, name="dictionary_delete"),
    path("ajax/categories/", views.ajax_categories, name="ajax_categories"),
    path("ajax/subcategories/", views.ajax_subcategories, name="ajax_subcategories"),
    path("api/", include(router.urls)),
]
