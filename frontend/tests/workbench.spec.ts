import { test, expect } from "@playwright/test";
import { readFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
const root = fileURLToPath(new URL("../../", import.meta.url));
async function demo(page: any) {
  await page.goto("/");
  if (
    await page
      .getByRole("button", { name: "Explore synthetic example" })
      .count()
  )
    await page
      .getByRole("button", { name: "Explore synthetic example" })
      .click();
  else
    await page.request.post("/api/examples/baseline").then(() => page.reload());
  await expect(
    page.getByText("All observed compute is accounted for"),
  ).toBeVisible();
}

test("empty workspace and synthetic accounting reconcile", async ({
  page,
  request,
}) => {
  for (const r of await (await request.get("/api/reports")).json())
    await request.delete("/api/reports/" + r.id);
  await page.goto("/");
  await expect(
    page.getByText("From metadata to a defensible conversation."),
  ).toBeVisible();
  await page.getByRole("button", { name: "Explore synthetic example" }).click();
  await expect(
    page.getByText("164 attributed + 116 idle + 80 unknown = 360 credits"),
  ).toBeVisible();
  await expect(page.getByText("4 candidates")).toBeVisible();
  await expect(page.getByText("1,080")).toBeVisible();
});
test("hypothetical recovery responds to user input without changing observations", async ({
  page,
}) => {
  await demo(page);
  await page.getByLabel("Hypothetical idle recovery").fill("50");
  await expect(page.locator(".scenario-value")).toHaveText("58 credits");
  await expect(page.getByText("174 USD at the supplied rate")).toBeVisible();
  await page.getByLabel("Hypothetical idle recovery").fill("0");
  await expect(page.locator(".scenario-value")).toHaveText("0 credits");
  await expect(
    page.getByText("164 attributed + 116 idle + 80 unknown = 360 credits"),
  ).toBeVisible();
});
test("query grouping and text filtering work", async ({ page }) => {
  await demo(page);
  await page.getByRole("button", { name: "Query costs" }).click();
  await expect(page.getByText("120 credits · 24 queries")).toBeVisible();
  await page
    .getByPlaceholder("Warehouse, tag or query ID")
    .fill("synthetic-202-03");
  await expect(page.locator("tbody tr")).toHaveCount(1);
  await expect(page.getByText("queries.csv#29")).toBeVisible();
});
test("review candidate opens matching warehouse evidence", async ({ page }) => {
  await demo(page);
  await page
    .locator("article")
    .filter({ hasText: "Investigate idle compute · BI_WH" })
    .getByRole("button")
    .click();
  await expect(page.getByRole("combobox")).toHaveValue("101");
  await expect(page.locator("tbody tr")).toHaveCount(24);
  await expect(page.locator("tbody tr").first()).toContainText(
    "metering.csv#2",
  );
});
test("method shows fingerprints and null handling", async ({ page }) => {
  await demo(page);
  await page.getByRole("button", { name: "Method", exact: true }).click();
  await expect(page.getByText("Keep null values unknown.")).toBeVisible();
  await expect(page.locator(".fingerprint code")).toHaveCount(3);
  await expect(
    page.getByText("Unknown compute includes null attribution", {
      exact: false,
    }),
  ).toBeVisible();
});
test("real file selection imports the documented four-file export", async ({
  page,
}) => {
  await demo(page);
  await page.getByRole("button", { name: "Import exports" }).click();
  const manifest = JSON.parse(
    readFileSync(root + "examples/baseline/manifest.json", "utf8"),
  );
  manifest.label = "Browser-imported evidence";
  await page
    .getByLabel("Export files")
    .setInputFiles([
      {
        name: "manifest.json",
        mimeType: "application/json",
        buffer: Buffer.from(JSON.stringify(manifest)),
      },
      ...["metering.csv", "queries.csv", "policies.csv"].map((name) => ({
        name,
        mimeType: "text/csv",
        buffer: readFileSync(root + "examples/baseline/" + name),
      })),
    ]);
  await page.getByRole("button", { name: "Analyze selected files" }).click();
  await expect(page.locator(".reportbar")).toContainText(
    "Browser-imported evidence",
  );
  await page.reload();
  await page.getByRole("button", { name: /Browser-imported evidence/ }).click();
  await expect(
    page.getByText("All observed compute is accounted for"),
  ).toBeVisible();
});
test("invalid import gives actionable error and preserves previous report", async ({
  page,
}) => {
  await demo(page);
  await page.getByRole("button", { name: "Import exports" }).click();
  await page
    .getByLabel("Export files")
    .setInputFiles({
      name: "manifest.json",
      mimeType: "application/json",
      buffer: Buffer.from("{}"),
    });
  await page.getByRole("button", { name: "Analyze selected files" }).click();
  await expect(page.getByRole("alert")).toContainText(
    "Select manifest.json, metering.csv",
  );
  await expect(
    page.getByText("All observed compute is accounted for"),
  ).toBeVisible();
});
test("downloads are actual portable HTML, JSON and safe CSV", async ({
  page,
}) => {
  await demo(page);
  for (const ext of ["HTML", "JSON", "CSV"]) {
    const [download] = await Promise.all([
      page.waitForEvent("download"),
      page.getByRole("link", { name: ext + " ↗", exact: true }).click(),
    ]);
    expect(download.suggestedFilename()).toContain("creditlens");
    const stream = await download.createReadStream();
    let content = "";
    for await (const chunk of stream!) content += chunk.toString();
    expect(content.length).toBeGreaterThan(100);
    if (ext === "JSON") expect(JSON.parse(content).totals.compute).toBe("360");
    if (ext === "HTML") expect(content).toContain("Bundle SHA-256");
  }
});
test("partial export withholds recent hours and deletion removes history", async ({
  page,
}) => {
  await demo(page);
  await page.getByRole("button", { name: "Load partial example" }).click();
  await expect(page.locator(".reportbar")).toContainText("Partial telemetry");
  await page.getByRole("button", { name: "Method", exact: true }).click();
  await expect(
    page.getByText("24 metering records are newer", { exact: false }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Delete report", exact: true })
    .click();
  await page
    .getByRole("button", { name: "Confirm delete", exact: true })
    .click();
  await expect(
    page.getByText("From metadata to a defensible conversation."),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: /Partial telemetry/ }),
  ).toHaveCount(0);
});
for (const width of [320, 390, 768, 1440])
  test(`usable layout at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 1050 });
    const errors: string[] = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await demo(page);
    await expect(
      page.getByRole("button", { name: "Import exports" }),
    ).toBeInViewport();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.getByRole("button", { name: "Evidence", exact: true }).click();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.getByRole("button", { name: "Method", exact: true }).click();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    expect(errors).toEqual([]);
  });
test("capture verified workbench screenshots", async ({ page }) => {
  await demo(page);
  mkdirSync(root + "docs/screenshots", { recursive: true });
  await page.screenshot({
    path: root + "docs/screenshots/overview.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Query costs" }).click();
  await page.screenshot({
    path: root + "docs/screenshots/query-costs.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Method", exact: true }).click();
  await page.screenshot({
    path: root + "docs/screenshots/method.png",
    fullPage: true,
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Overview", exact: true }).click();
  await page.screenshot({
    path: root + "docs/screenshots/mobile.png",
    fullPage: true,
  });
});
