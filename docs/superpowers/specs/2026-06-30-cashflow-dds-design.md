# Cashflow DDS Design

## Source Requirement

The source task is `/Users/deadman/Downloads/[back] Тестовое задание (backend-разработчик) (1).pdf`.

Build a Django web application for managing cash flow records (DDS): users can create, edit, delete, list, and filter money movement records; manage statuses, operation types, categories, and subcategories; and enforce dependencies between type, category, and subcategory.

## Approach

Use a standard Django MVT application with SQLite, Django ORM models, server-rendered templates, class/function based views, forms with server-side validation, lightweight JavaScript for dependent selects, and Django REST Framework read/write endpoints for the same core entities. This keeps the app simple to run while satisfying both the UI and backend evaluation criteria.

## Domain Model

- `Status`: extendable dictionary, seeded with `Бизнес`, `Личное`, `Налог`.
- `OperationType`: extendable dictionary, seeded with `Пополнение`, `Списание`.
- `Category`: extendable dictionary bound to one `OperationType`.
- `Subcategory`: extendable dictionary bound to one `Category`.
- `CashFlowRecord`: date, status, type, category, subcategory, amount in rubles, optional comment.

Rules:

- A category must belong to the selected type.
- A subcategory must belong to the selected category.
- Amount, type, category, and subcategory are required.
- Date defaults to the current date and can be edited manually.
- Comment is optional.

## UI

- Home page: dense operational table of DDS records with filters by date range, status, type, category, and subcategory.
- Record create/edit page: validated form with dependent category and subcategory selects.
- Dictionary management pages: list, create, edit, and delete statuses, types, categories, and subcategories.

The interface uses local CSS with a restrained business-tool style: clear navigation, compact forms, readable tables, and visible action buttons.

## API

DRF viewsets expose CRUD endpoints for statuses, operation types, categories, subcategories, and cash flow records. API serializers share the same dependency validation rules as forms.

## Verification

Automated Django tests cover model defaults, dependency validation, form filtering, list filters, CRUD screens, dictionary pages, and API validation. Manual verification runs the development server and exercises the main UI flow in a browser when available.
