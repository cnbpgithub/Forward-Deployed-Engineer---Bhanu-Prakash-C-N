"use strict";
// Assignment 1 - Part 1
// Variables related to healthcare patient data, with typeof printed for each.
// string
const patientName = "Ravi Kumar";
const bloodGroup = "O+";
const diagnosis = "Type 2 Diabetes";
// number
const patientAge = 45;
const heartRateBpm = 78;
const bodyTemperatureC = 36.8;
// boolean
const isInsured = true;
const isAdmitted = false;
// null (no allergies recorded yet)
const knownAllergies = null;
// undefined (discharge date not set yet)
let dischargeDate;
const variables = {
    patientName,
    bloodGroup,
    diagnosis,
    patientAge,
    heartRateBpm,
    bodyTemperatureC,
    isInsured,
    isAdmitted,
    knownAllergies,
    dischargeDate,
};
console.log("=== Patient variables and their typeof ===");
for (const [name, value] of Object.entries(variables)) {
    console.log(`${name.padEnd(18)} = ${String(value).padEnd(16)} -> typeof: ${typeof value}`);
}
// Note: typeof null is "object" in JavaScript. That is a long-standing quirk of
// the language, so use `value === null` to check for null.
console.log("\nknownAllergies === null ->", knownAllergies === null);
