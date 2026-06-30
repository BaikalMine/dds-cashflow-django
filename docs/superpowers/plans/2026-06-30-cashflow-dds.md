# Cashflow DDS Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a complete Django DDS cash-flow management web application from the provided PDF task.

**Architecture:** A Django project contains one `cashflow` app with ORM models, forms, HTML views, DRF API viewsets, templates, static CSS/JS, seed data, and focused tests. SQLite is the default database.

**Tech Stack:** Python 3.13, Django 5.2, Django REST Framework 3.16, SQLite, server-rendered HTML, local CSS, small vanilla JavaScript.

---

### Task 1: Bootstrap Django Project

**Files:**
- Create: `manage.py`
- Create: `cashflow_project/settings.py`
- Create: `cashflow_project/urls.py`
- Create: `cashflow_project/asgi.py`
- Create: `cashflow_project/wsgi.py`
- Create: `cashflow/apps.py`
- Create: `cashflow/tests.py`

- [ ] Write failing Django tests that import expected domain models, forms, views, and API routes.
- [ ] Run `python manage.py test` and confirm failures are caused by missing implementation.
- [ ] Add the minimal Django project and app scaffolding.
- [ ] Run `python manage.py test` and move to the next failing behavior.

### Task 2: Domain Models and Seeds

**Files:**
- Create: `cashflow/models.py`
- Create: `cashflow/migrations/0001_initial.py`
- Create: `cashflow/migrations/0002_seed_initial_dictionaries.py`
- Modify: `cashflow/tests.py`

- [ ] Test default record date, string representations, unique dictionary names, and dependency model relations.
- [ ] Implement models and migrations.
- [ ] Seed default statuses, types, categories, and subcategories from the PDF examples.
- [ ] Run model tests and confirm they pass.

### Task 3: Forms and Validation

**Files:**
- Create: `cashflow/forms.py`
- Modify: `cashflow/tests.py`

- [ ] Test required fields, invalid category/type combinations, invalid subcategory/category combinations, optional comment, and dependent queryset filtering.
- [ ] Implement `CashFlowRecordForm` and dictionary model forms.
- [ ] Run form tests and confirm they pass.

### Task 4: Web UI Views

**Files:**
- Create: `cashflow/views.py`
- Create: `cashflow/urls.py`
- Create templates under `templates/cashflow/`
- Create: `static/cashflow/app.css`
- Create: `static/cashflow/dependent-selects.js`
- Modify: `cashflow/tests.py`

- [ ] Test the home table, filters, create/edit/delete record flow, dictionary CRUD flow, and JSON dependent-select endpoints.
- [ ] Implement views, routes, templates, CSS, and JavaScript.
- [ ] Run view tests and confirm they pass.

### Task 5: DRF API

**Files:**
- Create: `cashflow/serializers.py`
- Create: `cashflow/api.py`
- Modify: `cashflow_project/urls.py`
- Modify: `cashflow/tests.py`

- [ ] Test API list/create behavior and dependency validation.
- [ ] Implement serializers and viewsets.
- [ ] Run API tests and confirm they pass.

### Task 6: Documentation and Final Verification

**Files:**
- Create: `README.md`
- Modify: `.gitignore`

- [ ] Document dependency installation, database setup, seed data, test execution, and server startup.
- [ ] Run `python manage.py makemigrations --check --dry-run`.
- [ ] Run `python manage.py test`.
- [ ] Run `python manage.py check`.
- [ ] Start `python manage.py runserver` and verify the application loads.
