
document.addEventListener("DOMContentLoaded", function () {

    const severityFilter =
        document.getElementById("severityFilter");

    const categoryFilter =
        document.getElementById("categoryFilter");

    const findingCards =
        document.querySelectorAll(".finding-card");

    const noMatches =
        document.getElementById("noMatches");

    function filterFindings() {

        if (!severityFilter || !categoryFilter) {
            return;
        }

        const selectedSeverity = severityFilter.value;
        const selectedCategory = categoryFilter.value;

        let visibleCount = 0;

        findingCards.forEach(function (card) {

            const severity = card.dataset.severity;
            const category = card.dataset.category;

            const severityMatches =
                selectedSeverity === "all" ||
                severity === selectedSeverity;

            const categoryMatches =
                selectedCategory === "all" ||
                category === selectedCategory;

            const shouldDisplay =
                severityMatches && categoryMatches;

            card.hidden = !shouldDisplay;

            if (shouldDisplay) {
                visibleCount++;
            }
        });

        if (noMatches) {
            noMatches.hidden = visibleCount !== 0;
        }
    }

    if (severityFilter) {
        severityFilter.addEventListener(
            "change",
            filterFindings
        );
    }

    if (categoryFilter) {
        categoryFilter.addEventListener(
            "change",
            filterFindings
        );
    }

});
