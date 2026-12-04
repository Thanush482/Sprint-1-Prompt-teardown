const assert = require("node:assert/strict");
const { reminderTime } = require("./corrected");

// Test 1: Correct two-hour reminder.
const reminder = reminderTime({
    date: "2026-12-10",
    time: "10:00"
});

assert.equal(reminder.toISOString(), "2026-12-10T02:30:00.000Z");

// Test 2: Missing time rejected.
assert.throws(
    () => reminderTime({ date: "2026-12-10" })
);

// Test 3: Invalid date rejected.
assert.throws(
    () => reminderTime({
        date: "2026-02-30",
        time: "10:00"
    }),
    /Invalid appointment date or time/
);

console.log("Test 1 passed: Reminder is exactly 2 hours before appointment");
console.log("Test 2 passed: Missing time rejected");
console.log("Test 3 passed: Invalid date rejected");
console.log("\nAll 3 timezone tests passed!");
