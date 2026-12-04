function reminderTime(appt) {
    if (!appt || typeof appt.date !== "string" || typeof appt.time !== "string") {
        throw new TypeError("Appointment must contain date and time strings");
    }

    if (!/^\d{4}-\d{2}-\d{2}$/.test(appt.date) ||
        !/^\d{2}:\d{2}$/.test(appt.time)) {
        throw new Error("Use date YYYY-MM-DD and time HH:mm");
    }

    const [year, month, day] = appt.date.split("-").map(Number);
    const [hour, minute] = appt.time.split(":").map(Number);

    const check = new Date(Date.UTC(year, month - 1, day));

    if (
        check.getUTCFullYear() !== year ||
        check.getUTCMonth() !== month - 1 ||
        check.getUTCDate() !== day ||
        hour > 23 ||
        minute > 59
    ) {
        throw new Error("Invalid appointment date or time");
    }

    // Interpret clinic time as IST (UTC+05:30), regardless of server timezone.
    const appointmentUtc = Date.UTC(year, month - 1, day, hour, minute) - (5 * 60 + 30) * 60 * 1000;

    // Return a Date representing the reminder instant.
    return new Date(appointmentUtc - 2 * 60 * 60 * 1000);
}

module.exports = { reminderTime };
