
document.addEventListener("DOMContentLoaded", function () {
    const stateSelect = document.getElementById("state_id");
    const lgSelect = document.getElementById("lg_id");
    const propertySelect = document.getElementById("property_id");

    function setupOtherOption(select, inputId) {
        if (!select) return;

        const input = document.getElementById(inputId);
        if (!input) return;

        function updateOtherField() {
            const isOther = select.value === "other";
            input.hidden = !isOther;
            input.required = isOther;

            if (!isOther) {
                input.value = "";
            }
        }

        select.addEventListener("change", updateOtherField);
        updateOtherField();
    }

    function resetSelect(select, placeholder) {
        select.innerHTML = "";

        const option = document.createElement("option");
        option.value = "";
        option.textContent = placeholder;
        select.appendChild(option);
    }

    async function loadLocalGovernments() {
        if (!stateSelect || !lgSelect) return;

        resetSelect(lgSelect, "Select your Local Government");

        if (!stateSelect.value || stateSelect.value === "other") {
            const other = document.createElement("option");
            other.value = "other";
            other.textContent = "Other";
            lgSelect.appendChild(other);
            lgSelect.dispatchEvent(new Event("change"));
            return;
        }

        try {
            const response = await fetch(
                `/api/local-governments/${stateSelect.value}`
            );

            if (!response.ok) {
                throw new Error("Could not load Local Governments");
            }

            const localGovernments = await response.json();

            localGovernments.forEach(function (lg) {
                const option = document.createElement("option");
                option.value = lg.id;
                option.textContent = lg.name;
                lgSelect.appendChild(option);
            });
        } catch (error) {
            console.error(error);
        }

        const other = document.createElement("option");
        other.value = "other";
        other.textContent = "Other";
        lgSelect.appendChild(other);

        lgSelect.dispatchEvent(new Event("change"));
    }

    async function loadProperties() {
        if (!propertySelect) return;

        resetSelect(propertySelect, "Select your property");

        try {
            const response = await fetch("/api/properties");

            if (!response.ok) {
                throw new Error("Could not load properties");
            }

            const properties = await response.json();

            properties.forEach(function (property) {
                const option = document.createElement("option");
                option.value = property.id;
                option.textContent = property.name;
                propertySelect.appendChild(option);
            });
        } catch (error) {
            console.error(error);
        }

        const other = document.createElement("option");
        other.value = "other";
        other.textContent = "Other";
        propertySelect.appendChild(other);

        propertySelect.dispatchEvent(new Event("change"));
    }

    setupOtherOption(stateSelect, "otherState");
    setupOtherOption(lgSelect, "otherLG");
    setupOtherOption(propertySelect, "otherProperty");

    if (stateSelect) {
        stateSelect.addEventListener("change", loadLocalGovernments);
        loadLocalGovernments();
    }

    loadProperties();
});
