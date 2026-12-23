// Scenario 2: The Bad Data Problem
// A partner team sends invoice data that is sometimes wrong. TypeScript interfaces
// disappear at runtime, so we check each record ourselves and keep only the valid ones.
//
// Run (from day5):
//   npx tsc -p homeworks/Scenario_2
//   node homeworks/Scenario_2/dist/scenario2-validation.js

// 1) The shape we expect ---------------------------------------------------------

interface InvoiceItem {
  description: string;
  quantity: number;
  unitPrice: number;
}

interface Invoice {
  invoiceNumber: string;
  customerName: string;
  totalAmount: number;
  items: InvoiceItem[];
}

// 2) Sample records from the partner team (unknown: we don't trust them yet) ------

const records: unknown[] = [
  // valid
  {
    invoiceNumber: "INV-001",
    customerName: "John Doe",
    totalAmount: 300,
    items: [
      { description: "Keyboard", quantity: 2, unitPrice: 100 },
      { description: "Mouse", quantity: 2, unitPrice: 50 },
    ],
  },
  // valid
  {
    invoiceNumber: "INV-002",
    customerName: "Jane Smith",
    totalAmount: 450,
    items: [{ description: "Monitor", quantity: 1, unitPrice: 450 }],
  },
  // broken: customerName is missing, and items[1].quantity is a string
  {
    invoiceNumber: "INV-003",
    totalAmount: 120,
    items: [
      { description: "Cable", quantity: 2, unitPrice: 20 },
      { description: "Adapter", quantity: "2", unitPrice: 40 },
    ],
  },
  // valid
  {
    invoiceNumber: "INV-004",
    customerName: "Ravi Kumar",
    totalAmount: 75,
    items: [{ description: "Headset", quantity: 1, unitPrice: 75 }],
  },
  // broken: totalAmount arrives as a string
  {
    invoiceNumber: "INV-005",
    customerName: "Priya Sharma",
    totalAmount: "250.00",
    items: [{ description: "Webcam", quantity: 1, unitPrice: 250 }],
  },
  // broken: items is null
  {
    invoiceNumber: "INV-006",
    customerName: "Arjun Rao",
    totalAmount: 500,
    items: null,
  },
];

// 3) Validation ------------------------------------------------------------------

// true when the value is a plain object (not null, not an array)
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

// Returns the list of reasons a record is not a valid Invoice (empty list = valid)
function getInvoiceProblems(record: unknown): string[] {
  if (!isObject(record)) {
    return ["record must be an object"];
  }

  const problems: string[] = [];

  if (typeof record.invoiceNumber !== "string") {
    problems.push("invoiceNumber must be a string");
  }
  if (typeof record.customerName !== "string") {
    problems.push("customerName must be a string");
  }
  if (typeof record.totalAmount !== "number") {
    problems.push("totalAmount must be a number");
  }

  // nested items
  if (!Array.isArray(record.items)) {
    problems.push("items must be an array");
  } else {
    record.items.forEach((item: unknown, index: number) => {
      if (!isObject(item)) {
        problems.push(`items[${index}] must be an object`);
        return;
      }
      if (typeof item.description !== "string") {
        problems.push(`items[${index}].description must be a string`);
      }
      if (typeof item.quantity !== "number") {
        problems.push(`items[${index}].quantity must be a number`);
      }
      if (typeof item.unitPrice !== "number") {
        problems.push(`items[${index}].unitPrice must be a number`);
      }
    });
  }

  return problems;
}

// Type guard: after isInvoice(record) is true, TypeScript treats record as an Invoice
function isInvoice(record: unknown): record is Invoice {
  return getInvoiceProblems(record).length === 0;
}

// 4) Separate valid and invalid records ------------------------------------------

const validInvoices: Invoice[] = [];
const rejected: { record: unknown; reasons: string[] }[] = [];

for (const record of records) {
  if (isInvoice(record)) {
    validInvoices.push(record); // no casting needed: record is an Invoice here
  } else {
    rejected.push({ record, reasons: getInvoiceProblems(record) });
  }
}

// 5) Print -----------------------------------------------------------------------

console.log(`===== Valid invoices (${validInvoices.length}) =====`);
for (const invoice of validInvoices) {
  console.log(`${invoice.invoiceNumber} | ${invoice.customerName} | ${invoice.totalAmount.toFixed(2)} | ${invoice.items.length} item(s)`);
}

console.log(`\n===== Rejected records (${rejected.length}) =====`);
for (const entry of rejected) {
  console.log(JSON.stringify(entry.record));
  for (const reason of entry.reasons) {
    console.log(`  - ${reason}`);
  }
}
