// Assignment 1 - Part 2
// A single patient object and an array of patient objects.

interface Address {
  street: string;
  city: string;
  zipcode: string;
}

interface Patient {
  id: number;
  age: number;
  name: string;
  email: string;
  address: Address;
  phone: string;
}

// Single patient object
const patient: Patient = {
  id: 1,
  age: 45,
  name: "Ravi Kumar",
  email: "ravi.kumar@example.com",
  address: {
    street: "12 MG Road",
    city: "Bengaluru",
    zipcode: "560001",
  },
  phone: "+91-9876543210",
};

console.log("=== Single patient ===");
console.log(patient);
console.log(`City of patient ${patient.name}: ${patient.address.city}`);

// Array of patient objects
const patients: Patient[] = [
  patient,
  {
    id: 2,
    age: 32,
    name: "Anita Sharma",
    email: "anita.sharma@example.com",
    address: { street: "45 Park Street", city: "Kolkata", zipcode: "700016" },
    phone: "+91-9123456780",
  },
  {
    id: 3,
    age: 67,
    name: "John Mathew",
    email: "john.mathew@example.com",
    address: { street: "8 Marine Drive", city: "Mumbai", zipcode: "400020" },
    phone: "+91-9988776655",
  },
  {
    id: 4,
    age: 24,
    name: "Priya Nair",
    email: "priya.nair@example.com",
    address: { street: "221 Anna Salai", city: "Chennai", zipcode: "600002" },
    phone: "+91-9001122334",
  },
];

console.log("\n=== All patients ===");
console.table(
  patients.map((p) => ({
    id: p.id,
    name: p.name,
    age: p.age,
    email: p.email,
    phone: p.phone,
    city: p.address.city,
    zipcode: p.address.zipcode,
  }))
);

console.log("\nTotal patients:", patients.length);
