
const form = document.getElementById("submissionForm");

form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const formData = new FormData(form);
    const result = document.getElementById("result");

    result.textContent = "Validating source code...";

    try {

        const response = await fetch("/submit-code", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        result.replaceChildren();

        // VALID CODE
        if (data.status === "success") {

            result.style.background = "#d4edda";
            result.style.color = "#155724";

            const heading = document.createElement("h3");
            heading.textContent = "Code Submission Successful";

            const status = document.createElement("p");
            status.textContent =
                "Validation Status: " + data.validation_status;

            const message = document.createElement("p");
            message.textContent =
                "Message: " + data.message;

            const id = document.createElement("p");
            id.textContent =
                "Submission ID: " + data.submission_id;

            result.append(heading, status, message, id);

        }

        // INVALID CODE
        else {

            result.style.background = "#f8d7da";
            result.style.color = "#721c24";

            const heading = document.createElement("h3");
            heading.textContent = "Code Validation Failed";

            const status = document.createElement("p");
            status.textContent =
                "Validation Status: " + (data.validation_status || "Invalid");

            const language = document.createElement("p");
            language.textContent =
                "Language: " + (data.language || "Unknown");

            const message = document.createElement("p");
            message.textContent =
                "Message: " + (data.message || "Validation failed");

            const line = document.createElement("p");
            line.textContent =
                "Error Line: " + (data.line ?? data.error_line ?? "Not available");

            const error = document.createElement("p");
            error.textContent =
                "Error Details: " + (data.error || "Not available");

            result.append(
                heading,
                status,
                language,
                message,
                line,
                error
            );
        }

    } catch (error) {

        console.error(error);

        result.textContent =
            "Unable to connect to the validation server.";

    }

});
