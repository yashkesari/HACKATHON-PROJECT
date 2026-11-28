// SnakeResQ AI - Emergency Report Sharing

function formatEmergencyReport(report) {

    const location = report.location || {};
    const identification = report.identification || {};

    const symptoms =
        (report.symptoms || []).join(", ") || "Unknown";

    const observations =
        (report.snake_observations || []).join(", ") || "Unknown";

    const species =
        (identification.possible_species || []).join(", ") || "Unknown";

    return [
        "SNAKERESQ AI - EMERGENCY REPORT",
        "--------------------------------",
        `Report ID: ${report.report_id}`,
        `Generated at: ${report.generated_at}`,
        `Patient: ${report.patient_name}`,
        `Age: ${report.age}`,
        `Bite time: ${report.bite_time}`,
        `Bite site: ${report.bite_site}`,
        `Reported symptoms: ${symptoms}`,
        `Snake observations: ${observations}`,
        `Possible species (unconfirmed): ${species}`,
        `Identification mode: ${identification.mode || "Unknown"}`,
        `Latitude: ${location.latitude ?? "Unavailable"}`,
        `Longitude: ${location.longitude ?? "Unavailable"}`,
        "Antivenom availability: Not verified",
        "--------------------------------",
        report.medical_notice
    ].join("\n");
}


// Copy the emergency report

async function copyEmergencyReport(report) {

    const text = formatEmergencyReport(report);

    try {

        await navigator.clipboard.writeText(text);
        alert("Emergency report copied successfully.");

    } catch (error) {

        console.error("Clipboard error:", error);
        alert("Copy unavailable. Please select and copy the displayed report manually.");
    }
}


// Share the emergency report

async function shareEmergencyReport(report) {

    const text = formatEmergencyReport(report);

    if (navigator.share) {

        try {

            await navigator.share({
                title: "SnakeResQ Emergency Report",
                text: text
            });

        } catch (error) {

            if (error.name !== "AbortError") {
                alert("Sharing unavailable. Please use the Copy Report button.");
            }
        }

    } else {

        await copyEmergencyReport(report);
    }
}