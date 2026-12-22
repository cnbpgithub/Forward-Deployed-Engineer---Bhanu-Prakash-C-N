// Day 5: variables and data types in TypeScript
// Run from the day5 folder:  node variables.ts


// ---------- 1. Ways to declare a variable ----------

var city: string = "Bengaluru";   // var: old way, can be declared again
let age: number = 25;             // let: value can change
const country: string = "India";  // const: value cannot change

age = 26; // allowed with let

console.log("var city      :", city);
console.log("let age       :", age);
console.log("const country :", country);


// ---------- 2. Primitive data types ----------

// (not called "name": TypeScript already has a global variable with that name)
let studentName: string = "Bhanu";              // string
let marks: number = 95.5;                       // number
let bigNumber: bigint = 12345678901234567890n;  // bigint (ends with n)
let isStudent: boolean = true;                  // boolean
let address: undefined;                         // undefined (no value given)
let phone: null = null;                         // null (empty on purpose)
let id: symbol = Symbol("id");                  // symbol (always unique)

console.log("\nstudentName :", studentName, "->", typeof studentName);
console.log("marks       :", marks, "->", typeof marks);
console.log("bigNumber   :", bigNumber, "->", typeof bigNumber);
console.log("isStudent   :", isStudent, "->", typeof isStudent);
console.log("address     :", address, "->", typeof address);
console.log("phone       :", phone, "->", typeof phone); // typeof null is "object" (a JavaScript quirk)
console.log("id          :", id.toString(), "->", typeof id);


// ---------- 3. Non-primitive data types ----------

let person: { name: string; age: number } = { name: "Bhanu", age: 26 };  // object
let colors: string[] = ["red", "green", "blue"];                         // array
function add(a: number, b: number): number {                             // function
    return a + b;
}

console.log("\nperson :", person, "->", typeof person);
console.log("colors :", colors, "->", typeof colors); // an array is also an "object"
console.log("add    :", add(2, 3), "->", typeof add);
