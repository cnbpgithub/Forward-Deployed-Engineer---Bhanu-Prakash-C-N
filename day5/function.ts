// Day 5: a function whose return type is an interface
// Run from the day5 folder:  node function.ts

interface Invoice {
    invoiceNumber: string;
    invoiceDate: Date;
    customerName: string;
    totalAmount: number;
}


// function signature
function getInvoice(): Invoice {
    return {
        invoiceNumber: "INV-001",
        invoiceDate: new Date("2024-06-26"),
        customerName: "John Doe",
        totalAmount: 100.0,
    };
}


// call the function and print what it returns
const invoice: Invoice = getInvoice();
console.log(invoice);
