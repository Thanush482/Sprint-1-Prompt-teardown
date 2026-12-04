const { reminderTime } = require("./flawed");

const appt = {
    date: "2026-11-14",
    time: "09:30"
};

const reminder = reminderTime(appt);

const ist = new Intl.DateTimeFormat("en-IN", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "long"
});

console.log("Environment timezone:", process.env.TZ);
console.log("Appointment:", appt.date, appt.time);
console.log("Reminder displayed in IST:", ist.format(reminder));
