// Assignment 1 - Part 1
// Variables related to healthcare patient data, with typeof printed for each.

// string
const patientName: string = "Ravi Kumar";
const bloodGroup: string = "O+";
const diagnosis: string = "Type 2 Diabetes";

// number
const patientAge: number = 45;
const heartRateBpm: number = 78;
const bodyTemperatureC: number = 36.8;

// boolean
const isInsured: boolean = true;
const isAdmitted: boolean = false;

// null (no allergies recorded yet)
const knownAllergies: string | null = null;

// undefined (discharge date not set yet)
let dischargeDate: string | undefined;

const variables: Record<string, unknown> = {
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
