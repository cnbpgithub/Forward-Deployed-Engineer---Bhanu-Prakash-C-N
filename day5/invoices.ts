// list of functions to read the invoices that matches the given invoice number

// invoice interface
interface Invoice {
    invoiceNumber: string;
    invoiceDate: Date;
    customerName: string;
    totalAmount: number;
}

// invoices array to store multiple invoices
let invoiceData: Invoice[] = [
    {
        invoiceNumber: "INV-001",
        invoiceDate: new Date("2024-06-26"),
        customerName: "John Doe",
        totalAmount: 100.0,
    },
    {
        invoiceNumber: "INV-002",
        invoiceDate: new Date("2024-06-27"),
        customerName: "Jane Smith",
        totalAmount: 200.0,
    }
];

// function to get invoice by invoice number using if condition
function getInvoiceByNumber(invoiceNumber: string): Invoice | undefined {
    // var -- scope : function scope and you can reassign the value of var variable
    // let -- scope : block scope and you can reassign the value of var variable
    // const -- scope : block scope but you cannot reassign the value of const variable
    var invoiceRecord = "";
    for (let invoice of invoiceData) {
        if (invoice.invoiceNumber === invoiceNumber) {
            return invoice;
        }
    }
    return undefined; // return undefined if no matching invoice is found
}

// call the function
let invoiceDetail: Invoice | undefined = getInvoiceByNumber("INV-001");
console.log(invoiceDetail); // prints the invoice details for INV-002
