const { reminderTime } = require("./corrected");

const appointments = [
    { date: "2026-11-14", time: "09:30" },
    { date: "2026-11-14", time: "01:00" },
    { date: "2026-11-15", time: "00:30" }
];

const ist = new Intl.DateTimeFormat("en-IN", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "short"
});

for (const appt of appointments) {
    const reminder = reminderTime(appt);
    console.log(
        `Appointment: ${appt.date} ${appt.time} IST -> Reminder: ${ist.format(reminder)} IST`
    );
}
