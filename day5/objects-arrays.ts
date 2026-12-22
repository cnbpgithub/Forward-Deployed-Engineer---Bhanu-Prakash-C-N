// Day 5: all JavaScript data types stored in an array and in an object
// Run from the day5 folder:  node objects-arrays.ts


// ---------- 1. An array holding one value of every type ----------

// A tuple type: it says which type sits at each position of the array,
// so TypeScript knows allTypes[8] is an array and allTypes[9] is a function
type AllTypes = [
    string,
    number,
    bigint,
    boolean,
    undefined,
    null,
    symbol,
    { name: string },
    string[],
    (a: number, b: number) => number,
];

let allTypes: AllTypes = [
    "Bhanu",                 // string
    95.5,                    // number
    12345678901234567890n,   // bigint
    true,                    // boolean
    undefined,               // undefined
    null,                    // null
    Symbol("id"),            // symbol
    { name: "Bhanu" },       // object
    ["red", "green"],        // array
    function add(a, b) {     // function (a and b get their number type from AllTypes)
        return a + b;
    },
];

console.log("Array length:", allTypes.length);

// Print each item with its position and its type
for (let i = 0; i < allTypes.length; i++) {
    let item = allTypes[i];

    console.log("index", i, ":", item, "->", typeof item);
}


// ---------- 2. The same types stored in an object ----------

let allTypesObject = {
    text: "Bhanu",
    marks: 95.5,
    bigNumber: 12345678901234567890n,
    isStudent: true,
    address: undefined,
    phone: null,
    id: Symbol("id"),
    person: { name: "Bhanu" },
    colors: ["red", "green"],
    add: function (a: number, b: number): number {
        return a + b;
    },
};

console.log("\nObject keys:", Object.keys(allTypesObject).length);

// Print each key with its value and its type
// (Object.entries gives [key, value] pairs, so no indexing with a string key is needed)
for (let [key, value] of Object.entries(allTypesObject)) {
    console.log(key, ":", value, "->", typeof value);
}


// ---------- 3. Reading values back ----------

console.log("\nallTypes[0]                :", allTypes[0]);
console.log("allTypes[8][1]             :", allTypes[8][1]);       // second item of the inner array
console.log("allTypes[9](2, 3)          :", allTypes[9](2, 3));    // call the function in the array
console.log("allTypesObject.person.name :", allTypesObject.person.name);
console.log("allTypesObject.add(4, 5)   :", allTypesObject.add(4, 5));

// typeof says "object" for an array, so use Array.isArray to check for one
console.log("Array.isArray(allTypes)    :", Array.isArray(allTypes));
