// Scenario 1: The Invoice Dashboard
// Fetch all invoices from the invoice API (day4/pg, uvicorn on localhost:8000)
// and print a report. Look up one invoice by number.
//
// Start the server first (from day4/pg):  python -m uvicorn main:app --port 8000
//
// Run (from day5):
//   npx tsc -p homeworks/Scenario_1
//   node homeworks/Scenario_1/dist/scenario1-dashboard.js            -> report only
//   node homeworks/Scenario_1/dist/scenario1-dashboard.js INV-101    -> report + look up INV-101

const BASE_URL = "http://localhost:8000";

// Shape of one invoice returned by the API
interface Invoice {
  invoice_id: string;
  vendor_name: string | null; // the customer; Optional in the Pydantic model, so it can be null
  amount: number;
  status: string;
  approval: string;
}

// Name used for an invoice whose vendor_name is null
const NO_CUSTOMER = "(no customer)";

function customerOf(invoice: Invoice): string {
  return invoice.vendor_name ?? NO_CUSTOMER;
}

// 1) Fetch -----------------------------------------------------------------------

// GET /invoices -> all invoices
async function fetchAllInvoices(): Promise<Invoice[]> {
  const response = await fetch(`${BASE_URL}/invoices`);
  if (!response.ok) {
    throw new Error(`GET /invoices failed with HTTP ${response.status}`);
  }
  return (await response.json()) as Invoice[];
}

// GET /invoices/{id} -> one invoice, or null when the server answers 404
async function fetchInvoiceByNumber(invoiceNumber: string): Promise<Invoice | null> {
  const response = await fetch(`${BASE_URL}/invoices/${encodeURIComponent(invoiceNumber)}`);
  if (response.status === 404) {
    return null;
  }
  if (!response.ok) {
    throw new Error(`GET /invoices/${invoiceNumber} failed with HTTP ${response.status}`);
  }
  return (await response.json()) as Invoice;
}

// 2) Report calculations ---------------------------------------------------------

function totalRevenue(invoices: Invoice[]): number {
  return invoices.reduce((sum, invoice) => sum + invoice.amount, 0);
}

function highestValueInvoice(invoices: Invoice[]): Invoice | undefined {
  if (invoices.length === 0) {
    return undefined;
  }
  return invoices.reduce((highest, invoice) => (invoice.amount > highest.amount ? invoice : highest));
}

// Set removes the duplicates
function uniqueCustomers(invoices: Invoice[]): string[] {
  return [...new Set(invoices.map(customerOf))];
}

function groupByCustomer(invoices: Invoice[]): Record<string, Invoice[]> {
  const groups: Record<string, Invoice[]> = {};
  for (const invoice of invoices) {
    const customer = customerOf(invoice);
    if (!groups[customer]) {
      groups[customer] = [];
    }
    groups[customer].push(invoice);
  }
  return groups;
}

// 3) Printing --------------------------------------------------------------------

function formatInvoice(invoice: Invoice): string {
  return `${invoice.invoice_id} | ${customerOf(invoice)} | ${invoice.amount.toFixed(2)} | ${invoice.status} | ${invoice.approval}`;
}

function printReport(invoices: Invoice[]): void {
  console.log("===== Invoice Dashboard =====");
  console.log(`Total number of invoices: ${invoices.length}`);
  console.log(`Total revenue: ${totalRevenue(invoices).toFixed(2)}`);

  const highest = highestValueInvoice(invoices);
  console.log(`Highest-value invoice: ${highest ? formatInvoice(highest) : "none"}`);

  console.log("\nCustomers:");
  for (const customer of uniqueCustomers(invoices)) {
    console.log(`  - ${customer}`);
  }

  console.log("\nInvoices grouped by customer:");
  const groups = groupByCustomer(invoices);
  for (const customer of Object.keys(groups)) {
    console.log(`  ${customer}:`);
    for (const invoice of groups[customer]) {
      console.log(`    ${formatInvoice(invoice)}`);
    }
  }
}

async function lookUpInvoice(invoiceNumber: string): Promise<void> {
  console.log(`\n===== Look up invoice ${invoiceNumber} =====`);
  const invoice = await fetchInvoiceByNumber(invoiceNumber);
  if (invoice === null) {
    console.log(`Sorry, we couldn't find invoice "${invoiceNumber}". Please check the number and try again.`);
    return;
  }
  console.log(formatInvoice(invoice));
}

// 4) Main ------------------------------------------------------------------------

async function main(): Promise<void> {
  const invoiceNumber = process.argv[2];

  try {
    const invoices = await fetchAllInvoices();
    printReport(invoices);

    if (invoiceNumber) {
      await lookUpInvoice(invoiceNumber);
    }
  } catch (error) {
    // fetch rejects when the server cannot be reached at all
    const message = error instanceof Error ? error.message : String(error);
    console.error(`Request failed: ${message}`);
    console.error("Is the invoice API running on localhost:8000?");
    process.exitCode = 1;
  }
}

main();
