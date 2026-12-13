// Optional browser acceptance test. Starts an isolated local simulator.
const { chromium, firefox, webkit } = require("playwright-core");
const { spawn } = require("node:child_process");
const { mkdtemp, rm } = require("node:fs/promises");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const { once } = require("node:events");
const assert = require("node:assert/strict");

async function main() {
  const name = process.argv[2] || "firefox";
  const engine = { chromium, firefox, webkit }[name];
  if (!engine) throw new Error("Choose chromium, firefox or webkit");
  const directory = await mkdtemp(join(tmpdir(), "trovis-browser-"));
  const python = process.env.PYTHON || (process.platform === "win32" ? "python" : "python3");
  const child = spawn(python, ["-B", "app.py", "--no-browser", "--port", "0", "--data-dir", directory],
    { cwd: __dirname, stdio: ["ignore", "pipe", "inherit"] });
  const closed = once(child, "close");
  let browser;
  try {
    const url = await Promise.race([
      once(child.stdout, "data").then(([chunk]) => chunk.toString().trim()),
      closed.then(() => { throw new Error("Local server failed to start"); })
    ]);
    browser = await engine.launch({ executablePath: process.env.BROWSER_EXE || undefined });
    const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    await page.goto(url);
    const state = () => page.evaluate(async () => (await fetch("/api/state")).json());
    const wait = predicate => page.waitForFunction(predicate, null, { timeout: 15000 });
    await wait(async () => (await (await fetch("/api/state")).json()).lastSuccess !== null);
    await page.locator("#language").selectOption("en");
    async function read() {
      const previous = (await state()).lastSuccess;
      await page.locator(".page:visible .read").click();
      await page.waitForFunction(async previous => (await (await fetch("/api/state")).json()).lastSuccess > previous,
        previous, { timeout: 15000 });
    }
    await read();
    await read();
    const before = (await state()).values["rk1.room.day"].v;
    const target = before < 40 ? before + 0.5 : before - 0.5;
    assert.equal((await state()).mode, "demo");
    await page.locator("[data-nav=records]").click();
    await page.locator("#backupConfig").click();
    await page.locator("#backupFiles a[download]").first().waitFor({timeout:60000});
    await page.reload();
    const downloadReady = page.waitForEvent("download");
    await page.locator("#backupFiles a[download]").first().click();
    const backup = await downloadReady;
    const backupPath = join(directory, "baseline.trovis-config.json");
    await backup.saveAs(backupPath);
    await page.locator("[data-nav=parameters]").click();
    await page.locator("input[data-id='rk1.room.day']").fill(String(target));
    await page.locator("#review").click();
    await page.locator("#send").click();
    await page.reload();
    await wait(async () => (await (await fetch("/api/state")).json()).jobs.some(j => j.type === "write" && j.status === "done"));
    await read();
    assert.equal((await state()).values["rk1.room.day"].v, target);
    assert.equal(await page.locator("html").getAttribute("lang"), "en");
    await page.locator("[data-nav=records]").click();
    await page.locator("#configFile").setInputFiles(backupPath);
    await page.locator("#previewConfig").click();
    await page.locator("#configPreview:visible").waitFor({timeout:60000});
    assert.ok((await page.locator("#configDifferences").innerText()).includes("°C"));
    if (await page.locator("#skipBlocked").isVisible()) {
      assert.equal(await page.locator("#applyConfig").isDisabled(), true);
      await page.locator("#skipBlocked").check();
    }
    // Cancel once to verify that opening the confirmation has no write effect.
    page.once("dialog", dialog => dialog.dismiss());
    await page.locator("#applyConfig").click();
    assert.equal((await state()).jobs.filter(j => j.type === "config-restore").length, 0);
    page.once("dialog", dialog => dialog.accept());
    await page.locator("#applyConfig").click();
    await page.waitForFunction(async () => (await (await fetch("/api/state")).json()).jobs.some(
      j => j.type === "config-restore" && j.status === "done"), null, {timeout:60000});
    await page.locator("[data-nav=overview]").click();
    await read();
    assert.equal((await state()).values["rk1.room.day"].v, before);
    await page.locator("[data-hours='48']").click();
    await page.setViewportSize({ width: 390, height: 844 });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.locator("#language").selectOption("de");
    assert.equal(await page.locator("html").getAttribute("lang"), "de");
    assert.deepEqual(errors, []);
    if (process.env.SCREENSHOT) {
      await page.setViewportSize({ width: 1320, height: 950 });
      await page.screenshot({path: process.env.SCREENSHOT});
    }
    console.log(JSON.stringify({ engine: name, version: browser.version(), twoFreshReads: true,
      write: [before, target], backupDownloadAfterReload:true, restore:[target,before],
      reload: true, languages: ["de","en"], mobileWidth: 390 }));
  } finally {
    try { if (browser) await browser.close(); } finally {
      child.kill();
      await closed.catch(() => {});
      await rm(directory, { recursive: true, force: true });
    }
  }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
