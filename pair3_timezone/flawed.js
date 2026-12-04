function reminderTime(appt) {
    const apptAt = new Date(`${appt.date}T${appt.time}`);
    return new Date(apptAt.getTime() - 2 * 60 * 60 * 1000);
}

module.exports = { reminderTime };
