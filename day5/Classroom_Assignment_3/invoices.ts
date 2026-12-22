// Classroom Assignment 3 - Activity 3
// Call the day4/pg FastAPI server with fetch, get one or more invoices,
// and check that each response matches the Invoice interface.
//
// Start the server first (from day4/pg):  python -m uvicorn main:app --port 8000
//
// Run:
//   npm run assignment3                      -> all invoices      (GET /invoices)
//   npm run assignment3 -- INV-101           -> one invoice       (GET /invoices/INV-101)
//   npm run assignment3 -- INV-101 INV-104   -> several invoices  (one GET per id)

const BASE_URL = process.env.INVOICE_API_URL ?? "http://127.0.0.1:8000";

// 1) Interface: the shape the API promises ---------------------------------------

// approval is set by the server (day4/pg services.determine_approval)
type ApprovalLevel = "STANDARD" | "MANAGER_REVIEW" | "FINANCE_REVIEW" | "INVALID";

interface Invoice {
  invoice_id: string;
  vendor_name: string | null; // Optional in the Pydantic model, so it can be null
  amount: number;
  status: string; // free text in the Pydantic model, "PENDING" by default
  approval: ApprovalLevel;
}

const APPROVALS: readonly string[] = ["STANDARD", "MANAGER_REVIEW", "FINANCE_REVIEW", "INVALID"];

// 2) Validation ----------------------------------------------------------------
// An interface exists only at compile time: TypeScript cannot check JSON that
// arrives at run time. So we compare the data against the interface field by
// field, and the type guard tells TypeScript it is an Invoice when it passes.

function invoiceProblems(data: unknown): string[] {
  if (typeof data !== "object" || data === null || Array.isArray(data)) {
    return ["expected an object"];
  }
  const d = data as Record<string, unknown>;
  const problems: string[] = [];

  if (typeof d.invoice_id !== "string" || d.invoice_id === "") {
    problems.push("invoice_id must be a non-empty string");
  }
  if (d.vendor_name !== null && typeof d.vendor_name !== "string") {
    problems.push("vendor_name must be a string or null");
  }
  if (typeof d.amount !== "number" || !Number.isFinite(d.amount) || d.amount <= 0) {
    problems.push("amount must be a number greater than 0");
  }
  if (typeof d.status !== "string" || d.status === "") {
    problems.push("status must be a non-empty string");
  }
  if (typeof d.approval !== "string" || !APPROVALS.includes(d.approval)) {
    problems.push(`approval must be one of ${APPROVALS.join(", ")}`);
  }
  return problems;
}

function isInvoice(data: unknown): data is Invoice {
  return invoiceProblems(data).length === 0;
}

// 3) fetch calls ---------------------------------------------------------------

async function getJson(path: string): Promise<{ status: number; body: unknown }> {
  const response = await fetch(`${BASE_URL}${path}`, {
    method: "GET",
    headers: { Accept: "application/json" },
  });
  return { status: response.status, body: await response.json() };
}

// GET /invoices -> Invoice[]
async function fetchAllInvoices(): Promise<Invoice[]> {
  const { status, body } = await getJson("/invoices");
  if (status !== 200) {
    throw new Error(`GET /invoices failed with HTTP ${status}`);
  }
  if (!Array.isArray(body)) {
    throw new Error("GET /invoices did not return an array");
  }

  const valid: Invoice[] = [];
  body.forEach((item, index) => {
    if (isInvoice(item)) {
      valid.push(item);
    } else {
      console.log(`  Invalid invoice at index ${index}: ${invoiceProblems(item).join("; ")}`);
    }
  });
  console.log(`Validated ${valid.length} of ${body.length} invoices against the Invoice interface.`);
  return valid;
}

// GET /invoices/{id} -> Invoice, or null when the server answers 404
async function fetchInvoice(invoiceId: string): Promise<Invoice | null> {
  const { status, body } = await getJson(`/invoices/${encodeURIComponent(invoiceId)}`);
  if (status === 404) {
    const detail = (body as { detail?: string }).detail ?? "not found";
    console.log(`  ${invoiceId}: ${detail}`);
    return null;
  }
  if (status !== 200) {
    throw new Error(`GET /invoices/${invoiceId} failed with HTTP ${status}`);
  }
  if (!isInvoice(body)) {
    console.log(`  ${invoiceId}: invalid response: ${invoiceProblems(body).join("; ")}`);
    return null;
  }
  return body;
}

// Several ids: send the requests together and keep the ones that came back valid
async function fetchInvoices(ids: string[]): Promise<Invoice[]> {
  const results = await Promise.all(ids.map(fetchInvoice));
  return results.filter((invoice): invoice is Invoice => invoice !== null);
}

// 4) Display -------------------------------------------------------------------

function displayInvoices(list: Invoice[]): void {
  if (list.length === 0) {
    console.log("No invoices to display.");
    return;
  }
  console.log(
    `\n${"ID".padEnd(9)} ${"Vendor".padEnd(15)} ${"Amount".padStart(12)}  ${"Status".padEnd(9)} Approval`
  );
  for (const inv of list) {
    console.log(
      `${inv.invoice_id.padEnd(9)} ${(inv.vendor_name ?? "-").padEnd(15)} ` +
        `${inv.amount.toFixed(2).padStart(12)}  ${inv.status.padEnd(9)} ${inv.approval}`
    );
  }
}

// Demo -------------------------------------------------------------------------

async function main(): Promise<void> {
  const ids = process.argv.slice(2).filter((arg) => !arg.startsWith("-"));

  try {
    if (ids.length === 0) {
      console.log(`GET ${BASE_URL}/invoices`);
      displayInvoices(await fetchAllInvoices());
    } else {
      console.log(`GET ${BASE_URL}/invoices/{id} for: ${ids.join(", ")}`);
      const invoices = await fetchInvoices(ids);
      console.log(`Validated ${invoices.length} of ${ids.length} requested invoices.`);
      displayInvoices(invoices);
    }
  } catch (error) {
    // fetch rejects when the server cannot be reached at all
    const message = error instanceof Error ? error.message : String(error);
    console.error(`Request failed: ${message}`);
    console.error("Is the day4/pg server running?  (cd day4/pg; python -m uvicorn main:app --port 8000)");
    process.exitCode = 1;
  }
}

main();
