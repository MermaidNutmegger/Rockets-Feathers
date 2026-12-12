// Browser runner for the public CSV link. No account or API credentials.
// Use Playwright 1.62.1 from the local browser tooling (see docs/COLLECTION.md).
const { chromium } = require("playwright");
const { readFile } = require("node:fs/promises");

async function download() {
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  try {
    const page = await browser.newPage({ timezoneId: "UTC" });
    await page.goto(process.argv[2], { waitUntil: "domcontentloaded" });
    const label = page.getByText(/The CSV file was last updated on \d/);
    await label.waitFor();
    const [file] = await Promise.all([
      page.waitForEvent("download"),
      page.getByText("Download the CSV file", { exact: true }).click(),
    ]);
    // Only the public time label and CSV cross the process boundary.
    const stamp = (await label.innerText()).match(/\d{1,2} [A-Za-z]+ \d{4} at \d{2}:\d{2} [AP]M/);
    if (!stamp) throw new Error("Missing publication time");
    process.stdout.write(stamp[0] + "\n");
    process.stdout.write(await readFile(await file.path()));
  } finally {
    await browser.close();
  }
}

download().catch(() => {
  console.error("Fuel Finder download failed. Check the public page and browser installation.");
  process.exitCode = 1;
});
