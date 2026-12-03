
document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("searchInput");
    const severityFilter = document.getElementById("severityFilter");
    const table = document.getElementById("findingsTable");
    const noResults = document.getElementById("noResults");

    const rows = table.querySelectorAll("tbody tr");

    function filterFindings() {

        const searchText = searchInput.value.toLowerCase().trim();
        const selectedSeverity = severityFilter.value.toLowerCase();

        let visibleCount = 0;

        rows.forEach(function (row) {

            // Ignore the empty-state row
            if (row.querySelector(".empty-message")) {
                return;
            }

            const rowText = row.textContent.toLowerCase();

            const badge = row.querySelector(".severity-badge");

            const rowSeverity = badge
                ? badge.textContent.toLowerCase().trim()
                : "";

            const matchesSearch = rowText.includes(searchText);

            const matchesSeverity =
                selectedSeverity === "" ||
                rowSeverity === selectedSeverity;

            if (matchesSearch && matchesSeverity) {
                row.style.display = "";
                visibleCount++;
            } else {
                row.style.display = "none";
            }

        });

        noResults.hidden = visibleCount !== 0;
    }

    searchInput.addEventListener("input", filterFindings);

    severityFilter.addEventListener("change", filterFindings);

});
