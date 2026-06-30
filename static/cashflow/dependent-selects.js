(function () {
    const form = document.querySelector("[data-dependent-form]");
    if (!form) {
        return;
    }

    const typeSelect = document.getElementById("id_operation_type");
    const categorySelect = document.getElementById("id_category");
    const subcategorySelect = document.getElementById("id_subcategory");
    const categoriesUrl = form.dataset.categoriesUrl;
    const subcategoriesUrl = form.dataset.subcategoriesUrl;

    function setOptions(select, results, emptyLabel) {
        const previousValue = select.value;
        select.innerHTML = "";
        const empty = document.createElement("option");
        empty.value = "";
        empty.textContent = emptyLabel;
        select.appendChild(empty);

        results.forEach((item) => {
            const option = document.createElement("option");
            option.value = item.id;
            option.textContent = item.name;
            select.appendChild(option);
        });

        if ([...select.options].some((option) => option.value === previousValue)) {
            select.value = previousValue;
        }
    }

    async function fetchOptions(url, params) {
        const query = new URLSearchParams(params);
        const response = await fetch(`${url}?${query.toString()}`, {
            headers: { "X-Requested-With": "XMLHttpRequest" },
        });
        if (!response.ok) {
            return [];
        }
        const payload = await response.json();
        return payload.results || [];
    }

    if (typeSelect && categorySelect) {
        typeSelect.addEventListener("change", async () => {
            const results = await fetchOptions(categoriesUrl, { type: typeSelect.value });
            setOptions(categorySelect, results, "Выберите категорию");
            setOptions(subcategorySelect, [], "Сначала выберите категорию");
        });
    }

    if (categorySelect && subcategorySelect) {
        categorySelect.addEventListener("change", async () => {
            const results = await fetchOptions(subcategoriesUrl, { category: categorySelect.value });
            setOptions(subcategorySelect, results, "Выберите подкатегорию");
        });
    }
})();
