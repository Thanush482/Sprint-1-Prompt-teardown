function reminderTime(appt) {
    if (
        !appt ||
        typeof appt.date !== "string" ||
        typeof appt.time !== "string"
    ) {
        throw new TypeError("Appointment must contain date and time strings");
    }

    if (
        !/^\d{4}-\d{2}-\d{2}$/.test(appt.date) ||
        !/^\d{2}:\d{2}$/.test(appt.time)
    ) {
        throw new Error("Use date YYYY-MM-DD and time HH:mm");
    }

    const [year, month, day] = appt.date.split("-").map(Number);
    const [hour, minute] = appt.time.split(":").map(Number);

    if (hour > 23 || minute > 59) {
        throw new Error("Invalid appointment date or time");
    }

    // setUTCFullYear avoids Date.UTC's special mapping of years 00–99 to 1900–1999.
    const wallClock = new Date(0);
    wallClock.setUTCFullYear(year, month - 1, day);
    wallClock.setUTCHours(hour, minute, 0, 0);

    if (
        wallClock.getUTCFullYear() !== year ||
        wallClock.getUTCMonth() !== month - 1 ||
        wallClock.getUTCDate() !== day
    ) {
        throw new Error("Invalid appointment date or time");
    }

    // Interpret clinic-local time as IST (UTC+05:30), independent of host timezone.
    const appointmentUtc = wallClock.getTime() - (5 * 60 + 30) * 60 * 1000;

    return new Date(appointmentUtc - 2 * 60 * 60 * 1000);
}

module.exports = { reminderTime };
