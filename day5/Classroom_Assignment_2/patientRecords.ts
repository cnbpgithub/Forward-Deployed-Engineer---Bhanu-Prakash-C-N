// Classroom Assignment 2 - Activity 2
// Patient records: interface, add, display, categorize, and interactive entry.
//
// Run:              npm run assignment2
// Interactive (5):  npm run assignment2 -- --interactive

import * as readline from "node:readline/promises";
import { stdin as input, stdout as output } from "node:process";

// 1) Interfaces --------------------------------------------------------------

interface MedicalHistory {
  type: string; // e.g. "Diabetes", "Hypertension", "None"
  fromWhen: Date; // when the condition was diagnosed
  familyHistory: boolean; // does the condition run in the family?
}

interface Patient {
  patientId: number;
  name: string;
  age: number;
  medicalHistory: MedicalHistory;
}

const SENIOR_CITIZEN_AGE = 60;

const patients: Patient[] = [];

// 2) Add a new patient to an array of patients ----------------------------------

function addPatient(list: Patient[], patient: Patient): Patient[] {
  if (list.some((p) => p.patientId === patient.patientId)) {
    console.log(`Patient with ID ${patient.patientId} already exists. Skipped.`);
    return list;
  }
  list.push(patient);
  console.log(`Added patient: ${patient.name} (ID ${patient.patientId})`);
  return list;
}

// 3) Display the details of all patients ----------------------------------------

function formatDate(date: Date): string {
  return date.toISOString().slice(0, 10); // YYYY-MM-DD
}

function displayPatients(list: Patient[]): void {
  console.log("\n=== Patient details ===");
  if (list.length === 0) {
    console.log("No patients to display.");
    return;
  }

  // a) for loop over the array
  for (let i = 0; i < list.length; i++) {
    const p = list[i];
    const history = p.medicalHistory;

    console.log(`\nPatient #${i + 1}`);
    console.log(`  ID             : ${p.patientId}`);
    console.log(`  Name           : ${p.name}`);
    console.log(`  Age            : ${p.age}`);
    console.log(`  Condition      : ${history.type}`);
    console.log(`  Since          : ${formatDate(history.fromWhen)}`);
    console.log(`  Family history : ${history.familyHistory ? "Yes" : "No"}`);

    // b) if statement: senior citizen check
    if (p.age > SENIOR_CITIZEN_AGE) {
      console.log(`  ** ${p.name} is a senior citizen. **`);
    }
  }
}

// 4) Categorize patients by medical history using a switch ----------------------

function categorizePatients(list: Patient[]): Record<string, string[]> {
  const categories: Record<string, string[]> = {
    Diabetes: [],
    Hypertension: [],
    None: [],
    Other: [],
  };

  for (const p of list) {
    switch (p.medicalHistory.type.trim().toLowerCase()) {
      case "diabetes":
        categories.Diabetes.push(p.name);
        break;
      case "hypertension":
        categories.Hypertension.push(p.name);
        break;
      case "none":
      case "":
        categories.None.push(p.name);
        break;
      default:
        categories.Other.push(`${p.name} (${p.medicalHistory.type})`);
    }
  }

  console.log("\n=== Patients by medical history ===");
  for (const [category, names] of Object.entries(categories)) {
    console.log(`${category.padEnd(13)}: ${names.length ? names.join(", ") : "-"}`);
  }
  return categories;
}

// 5) Optional: while loop to add multiple patients until the user stops ---------

async function addPatientsInteractively(list: Patient[]): Promise<void> {
  const rl = readline.createInterface({ input, output });
  let addMore = true;

  try {
    while (addMore) {
      console.log("\n--- Enter new patient details ---");
      const nextId = list.reduce((max, p) => Math.max(max, p.patientId), 0) + 1;

      const name = (await rl.question("Name: ")).trim();
      const age = Number(await rl.question("Age: "));
      const type = (await rl.question("Medical condition (Diabetes/Hypertension/None/other): ")).trim() || "None";
      const sinceText = (await rl.question("Since when (YYYY-MM-DD, blank = today): ")).trim();
      const family = (await rl.question("Family history? (y/n): ")).trim().toLowerCase();

      const fromWhen = sinceText ? new Date(sinceText) : new Date();

      if (!name || !Number.isInteger(age) || age < 0 || Number.isNaN(fromWhen.getTime())) {
        console.log("Invalid input (name, whole-number age and a valid date are required). Patient not added.");
      } else {
        addPatient(list, {
          patientId: nextId,
          name,
          age,
          medicalHistory: { type, fromWhen, familyHistory: family === "y" || family === "yes" },
        });
      }

      const answer = (await rl.question("Add another patient? (y/n): ")).trim().toLowerCase();
      addMore = answer === "y" || answer === "yes";
    }
  } finally {
    rl.close();
  }
}

// Demo -------------------------------------------------------------------------

async function main(): Promise<void> {
  addPatient(patients, {
    patientId: 1,
    name: "Ravi Kumar",
    age: 45,
    medicalHistory: { type: "Diabetes", fromWhen: new Date("2019-03-15"), familyHistory: true },
  });
  addPatient(patients, {
    patientId: 2,
    name: "Anita Sharma",
    age: 32,
    medicalHistory: { type: "None", fromWhen: new Date("2024-01-01"), familyHistory: false },
  });
  addPatient(patients, {
    patientId: 3,
    name: "John Mathew",
    age: 67,
    medicalHistory: { type: "Hypertension", fromWhen: new Date("2015-07-20"), familyHistory: true },
  });
  addPatient(patients, {
    patientId: 4,
    name: "Lakshmi Iyer",
    age: 72,
    medicalHistory: { type: "Asthma", fromWhen: new Date("2010-11-05"), familyHistory: false },
  });

  if (process.argv.includes("--interactive")) {
    await addPatientsInteractively(patients);
  }

  displayPatients(patients);
  categorizePatients(patients);
}

main();
