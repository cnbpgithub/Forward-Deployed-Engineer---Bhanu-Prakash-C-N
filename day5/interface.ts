// Day 5: Invoice and InvoiceItem interfaces
// Run from the day5 folder:  node interface.ts
//
// Both interfaces are exported, so any other .ts file can use them:
//   import type { Invoice, InvoiceItem } from "./interface.ts";

export interface Invoice {
    invoiceNumber: string;
    invoiceDate: Date;
    customerName: string;
    items: InvoiceItem[];
    totalAmount: number;
}

export interface InvoiceItem {
    description: string;
    quantity: number;
    unitPrice: number;
    totalPrice: number;
}


// ---------- Invoice items ----------
// totalPrice = quantity x unitPrice

const item1: InvoiceItem = {
    description: "Laptop",
    quantity: 1,
    unitPrice: 55000,
    totalPrice: 1 * 55000,
};

const item2: InvoiceItem = {
    description: "Wireless Mouse",
    quantity: 2,
    unitPrice: 750,
    totalPrice: 2 * 750,
};

const item3: InvoiceItem = {
    description: "USB-C Cable",
    quantity: 3,
    unitPrice: 300,
    totalPrice: 3 * 300,
};


// ---------- Invoice ----------
// totalAmount = sum of every item's totalPrice

const invoice: Invoice = {
    invoiceNumber: "INV-1001",
    invoiceDate: new Date("2026-12-22"),
    customerName: "Bhanu",
    items: [item1, item2, item3],
    totalAmount: item1.totalPrice + item2.totalPrice + item3.totalPrice,
};


// ---------- Print the invoice ----------

console.log("Invoice Number :", invoice.invoiceNumber);
console.log("Invoice Date   :", invoice.invoiceDate.toDateString());
console.log("Customer Name  :", invoice.customerName);

console.log("\nItems:");
for (const item of invoice.items) {
    console.log(`  ${item.description.padEnd(15)} qty: ${item.quantity}  unit price: ${item.unitPrice}  total: ${item.totalPrice}`);
}

console.log("\nTotal Amount   :", invoice.totalAmount);
