const assert = require("node:assert/strict");
const { reminderTime } = require("./corrected");

// 1. A 10:00 IST appointment gets a reminder at 08:00 IST.
assert.equal(
    reminderTime({ date: "2026-12-10", time: "10:00" }).toISOString(),
    "2026-12-10T02:30:00.000Z"
);

// 2. A reminder can fall on the previous calendar day.
assert.equal(
    reminderTime({ date: "2026-12-10", time: "01:00" }).toISOString(),
    "2026-12-09T17:30:00.000Z"
);

// 3. Years from 0001 to 0099 are handled without Date.UTC's 1900 offset.
assert.equal(
    reminderTime({ date: "0001-01-01", time: "10:00" }).toISOString(),
    "0001-01-01T02:30:00.000Z"
);

// 4. Missing time is rejected.
assert.throws(
    () => reminderTime({ date: "2026-12-10" }),
    TypeError
);

// 5. Incorrect date format is rejected.
assert.throws(
    () => reminderTime({ date: "2026/12/10", time: "10:00" }),
    /Use date/
);

// 6. Impossible calendar dates are rejected.
assert.throws(
    () => reminderTime({ date: "2026-02-30", time: "10:00" }),
    /Invalid appointment/
);

// 7. Invalid hours and minutes are rejected.
assert.throws(
    () => reminderTime({ date: "2026-12-10", time: "24:00" }),
    /Invalid appointment/
);
assert.throws(
    () => reminderTime({ date: "2026-12-10", time: "10:60" }),
    /Invalid appointment/
);

// 8. A valid leap-day appointment is accepted.
assert.equal(
    reminderTime({ date: "2024-02-29", time: "10:00" }).toISOString(),
    "2024-02-29T02:30:00.000Z"
);

console.log("All 8 timezone and date-boundary tests passed.");
