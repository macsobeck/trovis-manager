// Optional browser acceptance test. Starts an isolated local simulator.
const { chromium, firefox, webkit } = require("playwright-core");
const { spawn } = require("node:child_process");
const { mkdtemp, readFile, rm } = require("node:fs/promises");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const { once } = require("node:events");
const { setTimeout: delay } = require("node:timers/promises");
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
    const get = path => page.evaluate(async path => (await fetch(path, {cache:"no-store"})).json(), path);
    const state = () => get("/api/state");
    async function wait(probe, description) {
      const deadline = Date.now() + 15000;
      while (Date.now() < deadline) {
        const result = await probe();
        if (result) return result;
        await delay(50);
      }
      throw new Error("Timed out waiting for " + description);
    }
    await wait(async () => (await state()).lastSuccess !== null, "initial reading");
    await page.locator("#language").selectOption("en");
    async function submit(button, endpoint) {
      const request = page.waitForResponse(response => new URL(response.url()).pathname === endpoint &&
        response.request().method() === "POST");
      await page.locator(button).click();
      const response = await request;
      const body = await response.json();
      assert.equal(response.status(), 202, JSON.stringify(body));
      return body.id;
    }
    async function finished(id) {
      const path = "/api/jobs/" + id;
      const job = await wait(async () => {
        const job = await get(path);
        return ["done", "partial", "error"].includes(job.status) && job;
      }, path);
      assert.equal(job.status, "done", JSON.stringify(job));
      return job;
    }
    async function expectSubmissionNotice() {
      const language = await page.locator("#language").inputValue();
      const text = language === "de" ? "Auftrag angelegt" : "Job submitted";
      await page.waitForFunction(expected =>
        document.querySelector("#message:not([hidden]):not(.error)")?.textContent === expected, text);
    }
    async function read() {
      await page.locator("[data-nav=overview]").click();
      const job = await finished(await submit("#overview .read", "/api/read"));
      assert.equal(job.done, 14);
      await expectSubmissionNotice();
      return job;
    }
    await read();
    await read();
    const before = (await state()).values["rk1.room.day"].v;
    const target = before < 40 ? before + 0.5 : before - 0.5;
    assert.equal((await state()).mode, "demo");
    assert.equal(await page.title(), "TROVIS MANAGER · 5573-1");
    assert.equal(await page.locator("[data-nav=records]").textContent(), "Configuration");
    assert.equal(await page.locator("[data-nav=monitoring]").count(), 0);
    assert.equal(await page.locator("#overview .reading-register").count(), 14);
    assert.equal(await page.locator('#metrics [data-id="sensor.vf1"] .reading-register').textContent(), "HR40013");
    assert.equal(await page.locator('#readings [data-id="system.alarm"] .reading-register').textContent(), "CL1");
    assert.equal(await page.locator('#readings [data-id="heating.control-output"] .reading-register').textContent(), "HR40107");
    const flow = "sensor.vf1";
    const savedStyle = {color: "#7d36b1", pattern: "dash-dot"};
    const styleToggle = page.locator("#curveStyleToggle");
    await styleToggle.click();
    assert.equal(await page.locator("#curveSeries").inputValue(), flow);
    const colorInput = page.locator("#customCurveColor");
    const flowSwatch = page.locator('#legend [data-series="sensor.vf1"] .swatch');
    const chart = page.locator("#chart");
    const tooltip = page.locator("#chartTooltip");
    const chartsWidth = (await chart.boundingBox()).width;
    await page.getByRole("button", {name: "Collapse device readings to the right"}).click();
    await page.locator("#otherValues").waitFor({state: "hidden"});
    assert.ok((await chart.boundingBox()).width > chartsWidth + 250);
    await page.getByRole("button", {name: "Show device readings"}).click();
    await page.locator("#otherValues").waitFor({state: "visible"});
    assert.equal((await chart.boundingBox()).width, chartsWidth);
    const tooltipIds = () => tooltip.locator('.chart-tooltip-row').evaluateAll(rows => rows.map(row => row.dataset.series));
    async function hoverPlot(index = 0) {
      const position = await page.evaluate(index => {
        const plot = chartPlots[index];
        const rect = plot.canvas.getBoundingClientRect();
        const row = plot.rows.find(sample => plot.x(sample.ts) > plot.left + (plot.right - plot.left) * .45 &&
          plot.x(sample.ts) < plot.left + (plot.right - plot.left) * .75 &&
          plot.group.points.some(point => Number.isFinite(sample.values[point.id])));
        const sample = row || [...plot.rows].reverse().find(sample =>
          plot.group.points.some(point => Number.isFinite(sample.values[point.id])));
        return {
          x: Math.min(rect.left + plot.right - 1, Math.max(rect.left + plot.left + 1, rect.left + plot.x(sample.ts))),
          y: rect.top + (plot.top + plot.bottom) / 2
        };
      }, index);
      await page.mouse.move(position.x, position.y);
      await tooltip.waitFor({state:"visible"});
    }
    await page.waitForFunction(() => chartPlots[0]?.rows.length > 10);
    await hoverPlot();
    assert.deepEqual(await tooltipIds(), ['sensor.vf1','heating.flow.target','sensor.ruef1']);
    const hoverData = await page.evaluate(() => {
      const plot = chartPlots[0];
      const reading = nearestPlotSample(plot, chartPointer.x - plot.canvas.getBoundingClientRect().left);
      return {time:dateTime(reading.ts), values:plot.group.points.map(point => display(point, reading.values[point.id]))};
    });
    assert.equal(await page.locator('#chartTooltipTime').textContent(), hoverData.time);
    assert.deepEqual(await tooltip.locator('.chart-tooltip-value').allTextContents(), hoverData.values);
    assert.equal(await page.locator('#chartHoverMarks .chart-hover-marker').count(), 3);
    await page.locator('#legend [data-series="sensor.ruef1"]').click();
    await hoverPlot();
    assert.deepEqual(await tooltipIds(), ['sensor.vf1','heating.flow.target']);
    await page.locator('#legend [data-series="sensor.ruef1"]').click();
    await page.mouse.move(3, 3);
    assert.equal(await tooltip.isVisible(), false);
    const tablet = await browser.newPage({viewport: {width: 1024, height: 768}, hasTouch: true});
    try {
      await tablet.goto(url);
      await tablet.locator("#chart").scrollIntoViewIfNeeded();
      await tablet.waitForFunction(() => chartPlots[0]?.rows.length > 10);
      const positions = await tablet.evaluate(() => {
        const plot = chartPlots[0];
        const rect = plot.canvas.getBoundingClientRect();
        const rows = plot.rows.filter(row => plot.group.points.some(point => Number.isFinite(row.values[point.id])));
        return [.35, .65].map(fraction => ({
          x: Math.round(rect.left + plot.x(rows[Math.floor(rows.length * fraction)].ts)),
          y: Math.round(rect.top + (plot.top + plot.bottom) / 2),
        }));
      });
      const touchTooltip = tablet.locator("#chartTooltip");
      await tablet.touchscreen.tap(positions[0].x, positions[0].y);
      await touchTooltip.waitFor({state: "visible"});
      const touchTime = tablet.locator("#chartTooltipTime");
      const firstTime = await touchTime.textContent();
      assert.equal(await touchTooltip.locator(".chart-tooltip-row").count(), 3);
      await tablet.touchscreen.tap(positions[1].x, positions[1].y);
      assert.notEqual(await touchTime.textContent(), firstTime);
      assert.equal(await touchTooltip.isVisible(), true);
      await tablet.locator("#chartTitle").tap();
      await touchTooltip.waitFor({state: "hidden"});
    } finally {
      await tablet.close();
    }
    const gapSamples = await page.evaluate(() => {
      const rows = [{ts:10,values:{sample:40}}, {ts:20,values:{sample:42}}, {ts:40,values:{sample:null}}, {ts:80,values:{sample:35}}];
      const plot = {rows, group:{points:[{id:'sample'}]}, start:0, now:100, left:0, right:100, maxGap:15, x:time=>time};
      return [nearestPlotSample(plot, 16)?.ts, nearestPlotSample(plot, 50), nearestPlotSample(plot, 79)?.ts];
    });
    assert.deepEqual(gapSamples, [20, null, 80]);
    const gridPixels = await page.evaluate(() => {
      const canvas = document.createElement('canvas');
      canvas.style.cssText = 'position:fixed;left:-1000px;width:840px;height:200px';
      document.body.append(canvas);
      const group = {unit:'°C',points:[{id:'sensor.vf1'}],low:20,high:60};
      const plot = drawPlot(canvas,group,{rows:[],start:0,now:86400,maxGap:150});
      const ctx = canvas.getContext('2d');
      const dpr = devicePixelRatio || 1;
      const axis = plotAxis(group);
      const vertical = Math.round(plot.left+(plot.right-plot.left)/12);
      const horizontal = Math.round(plot.y((axis.ticks[0]+axis.ticks[1])/2));
      const pixel = (x,y) => Array.from(ctx.getImageData(Math.floor(x*dpr),Math.floor(y*dpr),1,1).data);
      const result = [pixel(vertical,plot.top+3),pixel(plot.left+3,horizontal)];
      canvas.remove();
      return result;
    });
    assert.deepEqual(gridPixels, [[230,234,227,255],[230,234,227,255]]);
    const canvasState = () => chart.evaluate(canvas => canvas.toDataURL());
    const defaultChart = await canvasState();
    await page.getByRole("button", {name: "Purple", exact: true}).click();
    await page.waitForFunction(() => document.getElementById("customCurveColor").value === "#9146a0");
    assert.notEqual(await canvasState(), defaultChart);
    await colorInput.fill(savedStyle.color);
    await page.locator('#curvePatterns [data-pattern="dash-dot"]').click();
    await wait(async () => {
      const current = (await state()).seriesStyles[flow];
      return current.color === savedStyle.color && current.pattern === savedStyle.pattern;
    }, "saved chart color and pattern");
    await page.waitForFunction(() => document.querySelector('#curvePatterns [data-pattern="dash-dot"]').getAttribute("aria-pressed") === "true");
    assert.match(await flowSwatch.evaluate(swatch => swatch.style.backgroundImage), /repeating-linear-gradient/);
    // Dense readings in a short section of a six-hour chart must leave the dash gaps visible.
    const runsByPattern = {};
    for (const pattern of ["solid", "dashed", "dotted", "dash-dot"]) {
      const button = page.locator(`#curvePatterns [data-pattern="${pattern}"]`);
      await button.click();
      await page.waitForFunction(pattern => document.querySelector(`#curvePatterns [data-pattern="${pattern}"]`)
        .getAttribute("aria-pressed") === "true", pattern);
      runsByPattern[pattern] = await page.evaluate(id => {
        const canvas = document.createElement("canvas");
        canvas.style.cssText = "position:fixed;left:-1000px;width:840px;height:200px";
        document.body.append(canvas);
        const rows = Array.from({length: 41}, (_, index) => ({ts: 15000 + index * 60, values: {[id]: 40}}));
        drawPlot(canvas, {unit: "°C", points: [{id}], low: 40, high: 40},
          {rows, start: 0, now: 21600, maxGap: 150});
        const pixels = canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height).data;
        const runs = [];
        let length = 0;
        for (let x = 0; x < canvas.width; x++) {
          let colored = false;
          for (let y = 0; y < canvas.height; y++) {
            const offset = (y * canvas.width + x) * 4;
            if (pixels[offset + 3] && pixels[offset + 2] > pixels[offset] + 12 &&
                pixels[offset + 2] > pixels[offset + 1] + 28) {
              colored = true;
              break;
            }
          }
          if (colored) length++;
          else if (length) { runs.push(length); length = 0; }
        }
        if (length) runs.push(length);
        canvas.remove();
        return runs;
      }, flow);
    }
    assert.equal(runsByPattern.solid.length, 1, JSON.stringify(runsByPattern));
    for (const pattern of ["dashed", "dotted", "dash-dot"]) {
      assert.ok(runsByPattern[pattern].length > 3, JSON.stringify(runsByPattern));
    }
    assert.equal(new Set(Object.values(runsByPattern).map(runs => JSON.stringify(runs))).size, 4);
    await page.setViewportSize({width: 390, height: 900});
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    assert.ok(await colorInput.isVisible());
    await page.locator("#otherValues .device-picker").click();
    await page.locator("#topDeviceOptions").waitFor({state: "visible"});
    assert.ok(await page.evaluate(() => document.getElementById("devicePickerDialog").scrollWidth <=
      document.getElementById("devicePickerDialog").clientWidth));
    await page.locator('#topDeviceOptions select[data-position="0"]').selectOption("sensor.rf1");
    await page.locator('#topDeviceOptions select[data-position="1"]').selectOption("sensor.ruef1");
    const customTop = ["sensor.rf1", "sensor.ruef1", "heating.flow.target", "sensor.af1"];
    await page.locator("#saveDeviceSelection").click();
    await page.locator("#devicePickerDialog").waitFor({state: "hidden"});
    await page.waitForFunction(top => JSON.stringify([...document.querySelectorAll("#metrics .metric")]
      .map(node => node.dataset.id)) === JSON.stringify(top), customTop);
    assert.deepEqual((await state()).topDevicePoints, customTop);
    assert.ok(await page.locator('#readings [data-id="sensor.vf1"]').isVisible());
    await page.setViewportSize({width: 1280, height: 900});
    await page.locator("[data-nav=maintenance]").click();
    await page.locator("#maintenance").waitFor();
    assert.equal(await page.locator("#maintenance h1").textContent(), "Maintenance");
    assert.equal(await page.locator("#measurementComparisons h2").textContent(), "Measurement comparisons");
    assert.deepEqual(await page.locator("#compareForm legend").allTextContents(), ["Baseline", "Comparison"]);
    assert.ok(await page.locator("#setA").isVisible());
    assert.ok(await page.locator("#setB").isVisible());
    assert.ok(await page.locator("#runSnapshotCompare").isDisabled());
    async function saveReading(name) {
      await page.locator("#snapshotName").fill(name);
      await page.locator("#snapshotForm button").click();
      return wait(async () => (await state()).snapshots.find(item => item.name === name), name);
    }
    const baseline = await saveReading("Before change");
    await page.locator("[data-nav=records]").click();
    assert.equal(await page.locator("#records h1").textContent(), "Configuration");
    const scope = page.locator("#configScope");
    await scope.filter({hasText: /Direct Modbus backup.*firmware 3\.08–3\.11/}).waitFor();
    await page.locator("#language").selectOption("de");
    await scope.filter({hasText: /Direkte Modbus-Sicherung.*Firmware 3\.08–3\.11/}).waitFor();
    await page.locator("#language").selectOption("en");
    await scope.filter({hasText: /Direct Modbus backup.*firmware 3\.08–3\.11/}).waitFor();
    assert.equal(await page.locator("#native-config h2").textContent(), "TROVIS-VIEW configuration files");
    await page.locator("#backupConfig").click();
    await page.locator("#backupFiles a[download]").first().waitFor({timeout:60000});
    await page.reload();
    const downloadReady = page.waitForEvent("download");
    await page.locator("#backupFiles a[download]").first().click();
    const backup = await downloadReady;
    const backupPath = join(directory, "baseline.trovis-config.json");
    await backup.saveAs(backupPath);
    const saved = JSON.parse(await readFile(backupPath, "utf8"));
    assert.deepEqual(saved.dashboard.seriesStyles[flow], savedStyle);
    assert.ok(saved.dashboard.devicePoints.includes("system.alarm"));
    assert.deepEqual(saved.dashboard.topDevicePoints, customTop);
    const backupComment = "Before changing the controller";
    const configActions = page.locator("#configFileDialog");
    await page.locator("#backupFiles").getByRole("button", {name: /Add comment/}).click();
    await configActions.getByLabel("Comment", {exact: true}).fill(backupComment);
    await configActions.getByRole("button", {name: "Save"}).click();
    await page.locator("#backupFiles").getByText(backupComment, {exact: true}).waitFor();
    await page.reload();
    await page.locator("#backupFiles").getByText(backupComment, {exact: true}).waitFor();
    await page.locator("[data-nav=parameters]").click();
    const checkedPoints = ["co1.f01", "rk1.controller.hysteresis", "week.hk1.mon"];
    const parameterTime = id => page.locator(`#params .paramrow[data-id="${id}"] .parameter-read-time`);
    await parameterTime(checkedPoints[0]).waitFor({state: "attached"});
    assert.equal(await parameterTime(checkedPoints[0]).getAttribute("datetime"), null);
    const parameters = await finished(await submit("#readParameters", "/api/parameters/read"));
    assert.equal(parameters.done, 406);
    await expectSubmissionNotice();
    const extras = await get("/api/state?parameters=1");
    for (const id of checkedPoints) {
      const expected = new Date(extras.parameterValues[id].ts * 1000).toISOString();
      await wait(async () => await parameterTime(id).getAttribute("datetime") === expected, "timestamp for " + id);
      assert.match(await parameterTime(id).evaluate(node => node.previousElementSibling.textContent), /^(CL|HR)\d+/);
      assert.equal(await parameterTime(id).evaluate(node => node.hidden), false);
    }
    assert.ok(extras.parameterValues["co1.f01"].ts < extras.parameterValues["rk1.controller.hysteresis"].ts);
    assert.equal(extras.parameterPoints.filter(p => p.write).length, 223);
    assert.deepEqual(await page.locator('#params > details').evaluateAll(rows => rows.map(row => row.dataset.group)),
      ['configuration','parameters','programs','sensors','identification','roomDisplay','logging']);
    assert.deepEqual(await page.locator('#params [data-group="programs"] > .parameter-branches > details')
      .evaluateAll(rows => rows.map(row => row.dataset.group)), ['schedule.hk1','schedule.dhw','schedule.zp']);
    assert.equal(await page.locator('#params [data-group="rk2"]').count(), 0);
    const parameterRows = selector => page.locator(selector + ' .paramrow').evaluateAll(rows => rows.map(row => row.dataset.id));
    const blockRows = id => parameterRows(`#params [data-group="${id}"]`);
    // The catalog retains hidden registers, including the PA9 expert parameters.
    const expertIds = ['monitoring.deviation', 'monitoring.window'];
    const hiddenForStandardHeating = p => expertIds.includes(p.id) ||
      ['rk1.primary.boost', 'rk1.binary.request', 'rk1.fixed.day', 'rk1.fixed.night'].includes(p.id) ||
      p.id.startsWith('rk1.four-point.');
    const meterIds = Array.from({length:6}, (_, i) =>
      ['address','type','mode'].map(field => `meter.wmz${i + 1}.${field}`)).flat();
    const expectedBlocks = {
      'co1.f03': ['co1.f03','rk1.return.limit-factor'],
      'co1.f05': ['co1.f05','rk1.floor-drying.56','rk1.floor-drying.59','rk1.floor-drying.60','rk1.floor-drying.61','rk1.floor-drying.62'],
      'co1.f09': ['co1.f09','rk1.short-adaptation.cycle','rk1.short-adaptation.kp'],
      'co1.f12': ['co1.f12','rk1.controller.kp','rk1.controller.tn','rk1.controller.tv','rk1.controller.ty','rk1.controller.hysteresis','rk1.controller.min-on','rk1.controller.min-off'],
      'co1.f13': ['co1.f13','rk1.controller.error-limit'],
      'co4.f03': ['co4.f03','dhw.return.limit-factor'],
      'co4.f06': ['co4.f06','dhw.parallel.timeout','dhw.parallel.temperature'],
      'co4.f08': ['co4.f08','dhw.priority.delay','dhw.priority.gain'],
      'co4.f12': ['co4.f12','dhw.controller.hysteresis','dhw.controller.min-on','dhw.controller.min-off','dhw.controller.kp','dhw.controller.tn','dhw.controller.tv','dhw.controller.ty'],
      'co4.f13': ['co4.f13','dhw.controller.error-limit'],
      'co4.f14': ['co4.f14','dhw.disinfection.weekday','dhw.disinfection.temperature','dhw.disinfection.start','dhw.disinfection.end','dhw.disinfection.hold'],
      'co5.f04': ['co5.f04','summer.start','summer.start-days','summer.end','summer.end-days','summer.outdoor-limit'],
      'co5.f05-f06': ['co5.f05','co5.f06','outdoor.adjustment-delay'],
      'co5.f09': ['co5.f09','frost.limit'],
      'co6.f10': ['co6.f10', ...meterIds],
      'co6.f11': ['co6.f11','meter.flow-limit','meter.heating-flow-limit','meter.dhw-flow-limit','meter.flow-correction'],
      'co6.f12': ['co6.f12','meter.dhw-power-limit','meter.power-correction'],
      'co8.f01': ['co8.f01'],
      'co8.f02': ['co8.f02'],
      'sensor-measurements': ['sensor.af1','sensor.sf1','sensor.sf2','sensor.rf2','sensor.ruef1','sensor.ruef2','sensor.rf1','sensor.vf1','sensor.vf2','sensor.vf3','sensor.vf4','sensor.fg1','sensor.fg2'],
      'sensor-operation': ['heating.control-output','heating.up1','hotwater.zp','hotwater.slp','rk1.operating-mode','dhw.operating-mode']
    };
    const inactiveInBothProfiles = new Set([
      ...['co1.f05','co1.f09','co1.f13','co4.f03','co4.f06','co4.f08','co4.f13','co4.f14']
        .flatMap(id => expectedBlocks[id].slice(1)),
      ...['rk1','dhw'].flatMap(group => ['kp','tn','tv','ty'].map(field => `${group}.controller.${field}`))
    ]);
    const inactiveModern = new Set([...inactiveInBothProfiles,
      ...['co5.f04','co6.f10','co6.f11','co6.f12'].flatMap(id => expectedBlocks[id].slice(1)),
      'outdoor.adjustment-delay'
    ]);
    const displayedParameters = extras.parameterPoints.filter(p => p.id !== 'co1.f15' &&
      !hiddenForStandardHeating(p) && !inactiveModern.has(p.id));
    assert.deepEqual((await parameterRows('#params')).sort(), displayedParameters.map(p => p.id).sort());
    for (const [id, ids] of Object.entries(expectedBlocks)) {
      assert.deepEqual(await blockRows(id), ids.filter(key => !inactiveModern.has(key)), id);
    }
    const modbusGroup = page.locator('#params [data-group="modbus"]');
    await modbusGroup.locator(':scope > summary').click();
    const busSwitch = modbusGroup.locator('select[data-id="co6.f10"]');
    await busSwitch.selectOption('1');
    assert.deepEqual(await blockRows('co6.f10'), expectedBlocks['co6.f10']);
    assert.equal((await get('/api/state?parameters=1')).parameterValues['co6.f10'].v, 0);
    const meterMode = modbusGroup.locator('select[data-id="meter.wmz1.mode"]');
    assert.equal(await meterMode.locator('option[value="129"]').count(), 1);
    await busSwitch.selectOption('0');
    assert.deepEqual(await blockRows('co6.f10'), ['co6.f10']);
    await busSwitch.selectOption('');
    const flowLimitSwitch = modbusGroup.locator('select[data-id="co6.f11"]');
    await flowLimitSwitch.selectOption('1');
    assert.deepEqual(await blockRows('co6.f11'), expectedBlocks['co6.f11']);
    await flowLimitSwitch.selectOption('');
    assert.deepEqual(await blockRows('co6.f11'), ['co6.f11']);
    await modbusGroup.locator(':scope > summary').click();
    const normalHeatingRows = ['rk1.curve.slope','rk1.curve.level','rk1.flow.minimum','rk1.flow.maximum',
      'rk1.outdoor.start.day','rk1.return.slope','rk1.return.level','rk1.return.base','rk1.return.maximum',
      'rk1.room.day','rk1.outdoor.stop.day','rk1.room.night','rk1.outdoor.stop.night'];
    assert.deepEqual(await blockRows('rk1'), normalHeatingRows);
    assert.deepEqual((await blockRows('dhw')).slice(0, 8), ['dhw.setpoint.minimum','dhw.setpoint.maximum','dhw.hysteresis','dhw.charging-boost','dhw.return.maximum','dhw.pump-lag','hotwater.target','dhw.setpoint.night']);
    for (const id of ['co1.f15', ...expertIds]) {
      assert.equal(await page.locator(`#params .paramrow[data-id="${id}"]`).count(), 0, id);
    }
    // Exercise read-back visibility for other heating configurations without changing the simulator.
    const heatingViews = await page.evaluate(() => {
      const saved = state.parameterValues;
      function rows(overrides) {
        state.parameterValues = {...saved};
        for (const [id, value] of Object.entries(overrides)) {
          state.parameterValues[id] = {...saved[id], v:value};
        }
        renderParams();
        return all('#params [data-group="rk1"] .paramrow').map(row => row.dataset.id);
      }
      try {
        return {
          fourPoint: rows({'co1.f11':1}),
          fixed: rows({'co1.f02':0, 'co1.f03':0}),
          demand: rows({'co1.f17':1}),
          noReturn: rows({'co1.f03':0})
        };
      } finally {
        state.parameterValues = saved;
        renderParams();
      }
    });
    assert.equal(heatingViews.fourPoint.filter(id => id.startsWith('rk1.four-point.')).length, 16);
    assert.ok(!heatingViews.fourPoint.includes('rk1.curve.slope'));
    assert.ok(!heatingViews.fourPoint.includes('rk1.return.maximum'));
    assert.deepEqual(heatingViews.fixed, ['rk1.flow.minimum','rk1.flow.maximum','rk1.fixed.day','rk1.fixed.night']);
    assert.deepEqual(heatingViews.demand, [...normalHeatingRows, 'rk1.binary.request']);
    assert.deepEqual(heatingViews.noReturn, normalHeatingRows.filter(id => !id.startsWith('rk1.return.')));
    assert.deepEqual(await blockRows('rk1'), normalHeatingRows);
    assert.equal(await page.locator('#params [data-group="sensors"] > .paramgrid .paramrow[data-id="system.alarm"]').count(), 1);
    if (process.env.TREE_SCREENSHOT) {
      await page.waitForFunction(() => !document.querySelector("#readParameters").disabled);
      await page.locator("#language").selectOption("de");
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({path:process.env.TREE_SCREENSHOT, fullPage:true});
      await page.locator("#language").selectOption("en");
    }
    const runtime = "rk1.controller.ty";
    const oldRuntime = extras.parameterValues[runtime].v;
    const newRuntime = oldRuntime + 1;
    const group = page.locator('#params details[data-group="rk1"]');
    await group.locator('summary').click();
    assert.equal(await group.locator(".paramgrid").evaluate(grid => getComputedStyle(grid).gridTemplateColumns.split(" ").length), 2);
    await page.evaluate(() => window.scrollTo(0, 750));
    assert.ok(await page.evaluate(() => scrollY > 0 && Math.abs(document.querySelector("#siteHeader").getBoundingClientRect().top) < 1));
    assert.equal(await page.locator("#siteFooter").textContent(), "Release 1.1.3 · Design by macsobeck");
    assert.equal(await page.locator("#parameters .device-picker").count(), 0);
    assert.equal(await page.locator("#parameters #deviceValues").count(), 0);
    await page.locator("#controllerValues > summary").click();
    assert.equal(await group.isVisible(), false);
    await page.locator("#controllerValues > summary").click();
    await page.locator("#onlyWritable").check();
    assert.equal(await page.locator("#params .paramrow.readonly").count(), 0);
    assert.deepEqual((await parameterRows('#params')).sort(), displayedParameters.filter(p => p.write || p.action).map(p => p.id).sort());
    await page.locator("#onlyWritable").uncheck();
    await page.setViewportSize({width:390, height:844});
    assert.equal(await group.locator(".paramgrid").evaluate(grid => getComputedStyle(grid).gridTemplateColumns.split(" ").length), 1);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.setViewportSize({width:1280, height:900});
    const configRk1 = page.locator('#params [data-group="config-rk1"]');
    await configRk1.locator(':scope > summary').click();
    const runtimeBlock = page.locator('#params [data-group="co1.f12"]');
    await runtimeBlock.locator(':scope > summary').click();
    assert.equal(await runtimeBlock.evaluate(node => node.open), false);
    await page.locator("#language").selectOption("de");
    assert.match(await runtimeBlock.locator(':scope > summary').textContent(), /Regelungsart/);
    assert.equal(await runtimeBlock.evaluate(node => node.open), false);
    await page.locator("#language").selectOption("en");
    await runtimeBlock.locator(':scope > summary').click();
    assert.equal(await runtimeBlock.evaluate(node => node.open), true);
    await runtimeBlock.locator('select[data-id="co1.f12"]').selectOption('1');
    assert.deepEqual(await blockRows('co1.f12'), expectedBlocks['co1.f12'].filter(id => !['rk1.controller.hysteresis','rk1.controller.min-on','rk1.controller.min-off'].includes(id)));
    if (process.env.PARAMETERS_SCREENSHOT) {
      await page.waitForFunction(() => !document.querySelector("#readParameters").disabled &&
        !document.querySelector('input[data-id="rk1.controller.ty"]').disabled);
      await page.locator("#language").selectOption("de");
      assert.equal(await group.locator("summary").textContent(), "Heizkreis Rk1");
      assert.equal(await page.locator('#params [data-group="dhw"] summary').textContent(), "Trinkwasserkreis");
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({path:process.env.PARAMETERS_SCREENSHOT});
      await page.locator("#language").selectOption("en");
    }
    await page.locator("input[data-id='rk1.room.day']").fill(String(target));
    await page.locator(`input[data-id='${runtime}']`).fill(String(newRuntime));
    const newSwitches = {};
    for (const id of ['co1.f01', 'co1.f02', 'co1.f03']) {
      newSwitches[id] = 1 - extras.parameterValues[id].v;
      await page.locator(`select[data-id="${id}"]`).selectOption(String(newSwitches[id]));
    }
    await page.locator('#params [data-group="schedule.hk1"] > summary').click();
    await page.locator('#params [data-id="week.hk1.mon"] button').click();
    await page.locator('#scheduleEntries select').nth(0).selectOption('360');
    await page.locator('#scheduleEntries select').nth(1).selectOption('1320');
    await page.locator('#scheduleForm button[type=submit]').click();
    await page.locator("#review").click();
    const write = await submit("#send", "/api/write");
    await page.reload();
    const result = await finished(write);
    assert.equal(result.results.find(row => row.id === "rk1.room.day").value, target, JSON.stringify(result));
    assert.equal(result.results.find(row => row.id === runtime).value, newRuntime);
    for (const id of Object.keys(newSwitches)) {
      assert.equal(result.results.find(row => row.id === id).value, newSwitches[id]);
    }
    assert.equal(result.results.filter(row => row.id.startsWith('week.hk1.mon.') && row.state === 'verified').length, 6);
    const readback = await read();
    assert.equal(readback.results.find(row => row.id === "rk1.room.day").value, target, JSON.stringify(readback));
    assert.equal(await page.locator("html").getAttribute("lang"), "en");
    await page.locator("[data-nav=maintenance]").click();
    const compared = await saveReading("After change");
    await page.locator("#runSnapshotCompare").click();
    await page.locator("#compareResults .diffrow").first().waitFor();
    const comparison = await page.locator("#compareResults").innerText();
    assert.ok(comparison.includes("Before change") && comparison.includes("After change"), comparison);
    if (process.env.MAINTENANCE_SCREENSHOT) {
      await page.locator("#language").selectOption("de");
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.screenshot({path: process.env.MAINTENANCE_SCREENSHOT});
      await page.locator("#language").selectOption("en");
    }
    const remove = page.getByRole("button", {name: "Delete reading snapshot · After change"});
    await remove.click();
    await page.locator("#cancelDeleteSnapshot").click();
    assert.equal((await state()).snapshots.length, 2);
    await remove.click();
    await page.locator("#confirmDeleteSnapshot").click();
    await page.locator("#deleteSnapshotDialog").waitFor({state:"hidden"});
    assert.deepEqual((await state()).snapshots.map(item => item.id), [baseline.id]);
    assert.notEqual(baseline.id, compared.id);
    assert.equal(await page.locator("#compareResults").textContent(), "");
    assert.ok(await page.locator("#runSnapshotCompare").isDisabled());
    await page.locator("[data-nav=overview]").click();
    await styleToggle.click();
    assert.equal(await colorInput.inputValue(), savedStyle.color);
    await page.locator("#resetCurveStyle").click();
    await page.waitForFunction(() => document.getElementById("customCurveColor").value === "#be332a");
    await page.locator("#otherValues .device-picker").click();
    await page.locator('#deviceOptions input[value="system.alarm"]').uncheck();
    await page.locator('#topDeviceOptions select[data-position="0"]').selectOption("sensor.vf1");
    await page.locator("#saveDeviceSelection").click();
    await page.locator("#devicePickerDialog").waitFor({state: "hidden"});
    assert.ok(!(await state()).devicePoints.some(point => point.id === "system.alarm"));
    await page.locator("[data-nav=records]").click();
    await page.locator("#configFile").setInputFiles(backupPath);
    await page.locator("#previewConfig").click();
    await page.locator("#configPreview:visible").waitFor({timeout:60000});
    assert.ok((await page.locator("#configDifferences").innerText()).includes("°C"));
    const comparisonSummary = page.locator("#configPreview > summary");
    const comparisonCount = (await state()).jobs.filter(job => job.type === "config-preview").length;
    await comparisonSummary.press("Enter");
    await page.locator("#configDifferences").waitFor({state: "hidden"});
    await page.locator("#language").selectOption("de");
    assert.equal(await comparisonSummary.textContent(), "Vergleichsergebnis");
    assert.ok(await page.locator("#configDifferences").isHidden());
    await page.locator("#language").selectOption("en");
    await comparisonSummary.click();
    await page.locator("#configDifferences").waitFor({state: "visible"});
    assert.equal((await state()).jobs.filter(job => job.type === "config-preview").length, comparisonCount);
    const facts = await page.locator("#configSource > div, #configSummary > div").evaluateAll(rows =>
      rows.map(row => ({label: row.querySelector("dt").textContent,
        value: row.querySelector("dd").textContent, y: row.getBoundingClientRect().top})));
    for (const name of ["File name", "Backup source", "Target", "Firmware version",
      "Eligible changes", "Unchanged", "Blocked", "Overview"]) {
      assert.ok(facts.find(fact => fact.label === name)?.value, name);
    }
    assert.equal(new Set(facts.map(fact => fact.y)).size, facts.length);
    assert.match(facts.find(fact => fact.label === "Overview").value, /Will be restored/);
    if (await page.locator("#skipBlocked").isVisible()) {
      assert.equal(await page.locator("#applyConfig").isDisabled(), true);
      await page.locator("#skipBlocked").check();
    }
    // Cancel once to verify that opening the confirmation has no write effect.
    page.once("dialog", dialog => dialog.dismiss());
    await page.locator("#applyConfig").click();
    assert.equal((await state()).jobs.filter(j => j.type === "config-restore").length, 0);
    page.once("dialog", dialog => dialog.accept());
    const restored = await finished(await submit("#applyConfig", "/api/config/restore"));
    assert.equal(restored.dashboardRestored, true);
    assert.deepEqual((await state()).seriesStyles[flow], savedStyle);
    assert.ok((await state()).devicePoints.some(point => point.id === "system.alarm"));
    assert.deepEqual((await state()).topDevicePoints, customTop);
    const commentedRow = page.locator("#backupFiles .backup-row").filter({hasText: backupComment});
    const deleteBackup = commentedRow.getByRole("button", {name: /^Delete/});
    await deleteBackup.click();
    await configActions.getByRole("button", {name: "Cancel"}).click();
    assert.equal(await commentedRow.count(), 1);
    await deleteBackup.click();
    await configActions.getByRole("button", {name: "Delete", exact: true}).click();
    await commentedRow.waitFor({state: "detached"});
    assert.deepEqual((await state()).configBackups.map(item => item.id), [restored.beforeBackupId]);
    await page.locator("[data-nav=overview]").click();
    await read();
    assert.equal((await state()).values["rk1.room.day"].v, before);
    assert.equal((await get("/api/state?parameters=1")).parameterValues[runtime].v, oldRuntime);
    await page.locator("[data-hours='48']").click();
    const swatches = await page.locator("#legend .swatch").evaluateAll(items => items.map(item => getComputedStyle(item).color));
    assert.equal(swatches.length, 13);
    assert.equal(new Set(swatches).size, swatches.length);
    assert.equal(await page.locator('#legend [data-series="system.alarm"]').count(), 0);
    const pumpSeries = page.locator('#legend [data-series="heating.up1"]');
    assert.equal(await pumpSeries.getAttribute("aria-pressed"), "false");
    await pumpSeries.click();
    await page.locator('#additionalPlots canvas[data-unit="switch"]').waitFor({state: "visible"});
    await hoverPlot(1);
    assert.ok((await tooltipIds()).includes('heating.up1'));
    assert.match(await tooltip.locator('[data-series="heating.up1"] .chart-tooltip-value').textContent(), /^(On|Off|—)$/);
    await pumpSeries.click();
    assert.equal(await page.locator('#additionalPlots canvas[data-unit="switch"]').count(), 0);
    await page.setViewportSize({ width: 390, height: 844 });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.locator("#language").selectOption("de");
    assert.equal(await page.locator("html").getAttribute("lang"), "de");
    assert.equal(await page.locator("#overview .trend h2").textContent(), "Temperaturverläufe");
    if (process.env.SCREENSHOT) {
      await page.setViewportSize({ width: 1320, height: 950 });
      await page.screenshot({path: process.env.SCREENSHOT});
    }
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.locator("[data-nav=connection]").click();
    await page.locator("#jobsPanel").waitFor({state: "hidden"});
    await page.locator("#pollSeconds").fill("0");
    await page.locator("#profileForm button[type=submit], #profileForm button:not([type])").click();
    await wait(async () => (await state()).pollSeconds === 0, "manual polling mode");
    await page.locator("[data-nav=overview]").click();
    for (let i = 0; i < 52; i++) await read();
    const jobsSummary = page.locator("#overview #jobsPanel > summary");
    await jobsSummary.waitFor({state: "visible"});
    await page.locator("#jobs").waitFor({state: "hidden"});
    await jobsSummary.press("Enter");
    await page.locator("#jobs").waitFor({state: "visible"});
    await jobsSummary.click();
    await page.locator("#jobs").waitFor({state: "hidden"});
    assert.ok(await page.locator("#clearJobs").isVisible());
    assert.ok(await page.locator("#clearJobs").isEnabled());
    await page.locator("#clearJobs").click();
    await page.locator("#cancelClearJobs").click();
    await page.locator("#jobs").waitFor({state: "hidden"});
    assert.equal((await state()).jobs.length, 50);
    await jobsSummary.press("Enter");
    await page.locator("#jobs").waitFor({state: "visible"});
    await page.waitForFunction(() => document.querySelectorAll("#jobs > details").length === 50);
    await page.locator("#jobs > details summary").first().click();
    await page.locator("#jobs > details[open] .jobdetails").first().waitFor({state: "visible"});
    assert.ok(await page.locator("#jobs").evaluate(node => node.scrollHeight > node.clientHeight));
    await jobsSummary.click();
    await page.locator("#jobs").waitFor({state: "hidden"});
    await page.locator("#clearJobs").click();
    await page.locator("#confirmClearJobs").click();
    await page.waitForFunction(() => !document.querySelector("#jobs > details"));
    assert.equal((await state()).jobs.length, 0);
    const next = await read();
    assert.equal((await state()).jobs[0].id, next.id);
    await page.locator("[data-nav=maintenance]").click();
    await page.locator("#maintenanceLocalData #resetData").click();
    await page.locator("#cancelReset").click();
    assert.equal((await state()).dataReset, null);
    await page.locator("#resetData").click();
    await page.locator("#confirmReset").click();
    await page.locator("#resetDialog").waitFor({state:"hidden"});
    assert.equal((await state()).dataReset.scope, "history");
    assert.equal((await state()).configBackups.length > 0, true);
    await page.locator("[data-nav=overview]").click();
    await page.waitForFunction(() => /Noch keine/.test(document.querySelector("#plotMessage").textContent));
    await page.locator("[data-nav=maintenance]").click();
    await page.locator("#maintenanceLocalData #resetData").click();
    await page.locator("[name=resetScope][value=all]").check();
    await page.locator("#confirmReset").click();
    await page.locator("#resetDialog").waitFor({state:"hidden"});
    assert.equal((await state()).dataReset.scope, "all");
    assert.equal((await state()).configBackups.length, 0);
    await page.waitForFunction(() => document.querySelector("#savedSnapshots").hidden);

    await page.locator("[data-nav=connection]").click();
    assert.equal(await page.locator("#connection #controllerMaintenance, #connection #maintenanceLocalData").count(), 0);
    assert.equal(await page.locator('#controller option[value="5573-1-311"]').textContent(), "5573-1 · FW 3.08–3.11");
    assert.equal(await page.locator('#controller option[value="5573-214"]').textContent(), "5573 · FW 2.10–2.19");
    const connectionMode = page.locator("#mode");
    assert.equal(await connectionMode.locator('[value="rtu_over_tcp"]').textContent(), "Modbus RTU over TCP · Direkt");
    await connectionMode.selectOption("rtu_over_tcp");
    assert.equal(await page.locator("#connectionHostLabel").textContent(), "Adapter-Host");
    for (const id of ["host", "port", "unit", "timeout"]) {
      assert.equal(await page.locator("#" + id).isEnabled(), true);
    }
    await connectionMode.selectOption("demo");
    assert.equal(await page.locator("#host").isDisabled(), true);
    const simulatorOption = page.locator("#simulatorMode");
    assert.equal(await simulatorOption.textContent(), "interner 5573-1 Simulator");
    await page.locator("#controller").selectOption("5573-214");
    assert.equal(await simulatorOption.textContent(), "interner 5573 Simulator");
    assert.equal((await state()).controller.model, "5573-1");
    await page.locator("#language").selectOption("en");
    assert.equal(await simulatorOption.textContent(), "Internal 5573 simulator");
    await page.locator("#language").selectOption("de");
    await page.locator("#pollSeconds").fill("0");
    await page.locator("#profileForm button[type=submit], #profileForm button:not([type])").click();
    await page.waitForFunction(() => document.querySelector("#brandModel").textContent === "5573");
    assert.equal((await state()).controller.firmware, "2.14");
    await page.locator("[data-nav=parameters]").click();
    await finished(await submit("#readParameters", "/api/parameters/read"));
    const legacyParameters = await get("/api/state?parameters=1");
    const legacyReadTime = new Date(legacyParameters.parameterValues["co1.f02"].ts * 1000).toISOString();
    await wait(async () => await parameterTime("co1.f02").getAttribute("datetime") === legacyReadTime,
      "legacy profile values rendered");
    assert.deepEqual((await parameterRows('#params')).sort(), legacyParameters.parameterPoints.filter(p => !hiddenForStandardHeating(p) && !inactiveInBothProfiles.has(p.id)).map(p => p.id).sort());
    assert.deepEqual(await blockRows('rk1'), normalHeatingRows);
    assert.deepEqual(await blockRows('co1.f12'), expectedBlocks['co1.f12'].filter(id => !inactiveInBothProfiles.has(id)));
    assert.deepEqual(await blockRows('co5.f04'), expectedBlocks['co5.f04'].slice(1));
    assert.deepEqual(await blockRows('co6.f11'), expectedBlocks['co6.f11'].slice(1));
    assert.equal(await page.locator('#params [data-group="co8.f01"]').count(), 0);
    await page.locator("[data-nav=overview]").click();
    await page.waitForFunction(() => document.querySelector(".overview-profile [data-t=profileLine]").textContent.includes("FW 2.14"));
    await page.locator("#otherValues .device-picker").click();
    await page.locator("#deviceFilter").fill("Betriebsmodus");
    await page.locator('#deviceOptions input[value="rk1.operating-mode"]').check();
    await page.locator("#deviceFilter").fill("HR40140");
    await page.locator('#deviceOptions input[value="meter.flow-limit"]').check();
    await page.locator("#deviceFilter").fill("HR40107");
    await page.locator('#deviceOptions input[value="heating.control-output"]').check();
    await page.locator("#deviceFilter").fill("HR41065");
    await page.locator('#deviceOptions input[value="rk1.controller.kp"]').check();
    await page.locator("#deviceFilter").fill("HR41006");
    await page.locator('#deviceOptions input[value="rk1.curve.slope"]').check();
    await page.locator("#deviceFilter").fill("AF1");
    await page.locator('#deviceOptions input[value="sensor.af1"]').uncheck();
    await page.locator("#saveDeviceSelection").click();
    await page.locator("#devicePickerDialog").waitFor({state:"hidden"});
    await wait(async () => (await get("/api/history?hours=6")).samples.some(
      sample => Number.isFinite(sample.values["meter.flow-limit"])), "history after changing device selection");
    await page.reload();
    await page.waitForFunction(() => document.getElementById("controller").value === "5573-214");
    assert.equal(await simulatorOption.textContent(), "interner 5573 Simulator");
    const flowSeries = page.locator('#legend [data-series="meter.flow-limit"]');
    await flowSeries.waitFor({state: "visible"});
    assert.equal(await page.locator('#legend [data-series="sensor.af1"], #legend [data-series="rk1.operating-mode"]').count(), 0);
    assert.equal(await page.locator('#readings [data-id="meter.flow-limit"] .reading-register').textContent(), "HR40140");
    const controlOutput = page.locator('#readings [data-id="heating.control-output"]');
    assert.equal(await controlOutput.locator('.reading-register').textContent(), "HR40107");
    assert.match(await controlOutput.textContent(), /8\s*%/);
    assert.equal(await controlOutput.locator('button').count(), 0);
    assert.equal(await flowSeries.getAttribute("aria-pressed"), "false");
    await flowSeries.click();
    await page.locator('#additionalPlots canvas[data-unit="m³/h"]').waitFor({state: "visible"});
    await flowSeries.click();

    const kpSeries = page.locator('#legend [data-series="rk1.controller.kp"]');
    assert.equal(await kpSeries.getAttribute("aria-label"), "Verstärkungsfaktor Kp HK1");
    assert.match(await page.locator('#readings [data-id="rk1.controller.kp"]').textContent(), /Verstärkungsfaktor Kp HK1/);
    const slopeSeries = page.locator('#legend [data-series="rk1.curve.slope"]');
    const unitlessPlot = page.locator('#additionalPlots .additional-plot:has(canvas[data-unit=""])');
    const subtitle = unitlessPlot.locator('h3');
    await kpSeries.click();
    assert.equal(await subtitle.textContent(), "Verstärkungsfaktor Kp HK1");
    assert.equal(await unitlessPlot.locator('canvas').getAttribute('aria-label'), "Verstärkungsfaktor Kp HK1");
    await page.locator("#language").selectOption("en");
    assert.equal(await subtitle.textContent(), "Proportional gain Kp HC1");
    await page.locator("#language").selectOption("de");
    await slopeSeries.click();
    assert.equal(await subtitle.textContent(), "Ohne Einheit");
    await slopeSeries.click();
    assert.equal(await subtitle.textContent(), "Verstärkungsfaktor Kp HK1");
    await kpSeries.click();

    const quickMode = page.locator('#readings [data-id="rk1.operating-mode"] button');
    await quickMode.click();
    assert.deepEqual(await page.locator("#deviceEditField select option").evaluateAll(options =>
      options.slice(1).map(o => o.textContent)), ["Auto", "Standby", "Day", "Night"]);
    await page.locator("#deviceEditField select").selectOption("4");
    await page.locator("#deviceEditForm button[type=submit]").click();
    const mode = await finished(await submit("#send", "/api/write"));
    await expectSubmissionNotice();
    assert.deepEqual(mode.results.map(item => [item.id, item.value]), [["rk1.operating-mode", 4]]);

    await page.locator("#reviewPanel").waitFor({state: "hidden"});
    await page.locator("[data-nav=parameters]").click();
    let calendarWrites = 0;
    page.on("request", request => {
      if (request.method() === "POST" && new URL(request.url()).pathname === "/api/write") {
        calendarWrites++;
      }
    });
    async function openCalendar(id, groupId) {
      for (const id of ["parameters", "across", groupId]) {
        const group = page.locator('#params [data-group="' + id + '"]');
        if (!(await group.evaluate(details => details.open))) {
          await group.locator(":scope > summary").click();
        }
      }
      await page.locator('#params [data-id="' + id + '"] button').click();
      await page.locator("#calendarEditor").waitFor();
    }
    await openCalendar("calendar.holidays", "holiday");
    await page.locator("#addCalendarEntry").click();
    await page.locator(".calendar-date").fill("31.02.");
    await page.locator(".calendar-comment").fill("Weihnachten");
    await page.locator("#previewCalendar").click();
    await page.locator("#calendarError").waitFor();
    assert.equal(calendarWrites, 0);
    await page.locator(".calendar-date").fill("25.12.2026");
    await page.locator("#previewCalendar").click();
    const publicHoliday = await page.locator("#calendarComparison").innerText();
    assert.ok(publicHoliday.includes("25.12.") && publicHoliday.includes("Weihnachten"), publicHoliday);
    assert.ok(await page.locator("#calendarPreview").isVisible());
    assert.equal(calendarWrites, 0);
    await page.locator("#backCalendar").click();
    assert.equal(await page.locator(".calendar-comment").inputValue(), "Weihnachten");
    await page.locator("#previewCalendar").click();
    const holiday = await finished(await submit("#confirmCalendar", "/api/write"));
    assert.equal(holiday.done, 20);
    await page.locator("#calendarStatus").waitFor();
    await page.waitForFunction(() => document.querySelector("#calendarStatus").textContent.includes("Gespeichert"));
    await page.locator("#cancelCalendar").click();

    await openCalendar("calendar.vacations", "vacation");
    await page.locator("#addCalendarEntry").click();
    await page.locator(".calendar-date").nth(0).fill("28.12.");
    await page.locator(".calendar-date").nth(1).fill("2027-01-05");
    await page.locator(".calendar-comment").fill("Winterurlaub");
    await page.locator(".calendar-circuits input[value='1']").check();
    await page.locator(".calendar-circuits input[value='8']").check();
    await page.locator("#previewCalendar").click();
    const vacation = await page.locator("#calendarComparison").innerText();
    for (const text of ["28.12.–05.01.", "Winterurlaub", "Heizung Rk1", "Trinkwasser"]) {
      assert.ok(vacation.includes(text), vacation);
    }
    assert.equal(calendarWrites, 1);
    if (process.env.FEATURE_SCREENSHOT) {
      await page.screenshot({path: process.env.FEATURE_SCREENSHOT});
    }
    await page.setViewportSize({width: 390, height: 844});
    assert.equal(await page.locator("#calendarComparison").evaluate(grid =>
      getComputedStyle(grid).gridTemplateColumns.split(" ").length), 1);
    await page.setViewportSize({width: 1280, height: 900});
    assert.equal((await finished(await submit("#confirmCalendar", "/api/write"))).done, 30);
    await page.waitForFunction(() => document.querySelector("#calendarStatus").textContent.includes("Gespeichert"));
    await page.locator("#cancelCalendar").click();
    await page.reload();
    await openCalendar("calendar.vacations", "vacation");
    assert.equal(await page.locator(".calendar-comment").inputValue(), "Winterurlaub");
    await page.locator("#cancelCalendar").click();

    await page.locator("[data-nav=maintenance]").click();
    assert.equal(await page.locator("#maintenance h1").textContent(), "Wartung");
    assert.equal(await page.locator("[data-nav=records]").textContent(), "Konfiguration");
    assert.equal(await page.locator("#measurementComparisons h2").textContent(), "Messvergleiche");
    assert.deepEqual(await page.locator("#controllerMaintenance button").evaluateAll(buttons => buttons.map(button => button.id)),
      ["restartController", "changeStation"]);
    await page.locator("#changeStation").click();
    await page.locator("#stationUnit").fill("13");
    await finished(await submit("#confirmStation", "/api/station/adopt"));
    await page.locator("#stationDialog").waitFor({state:"hidden"});
    await page.waitForFunction(() => document.querySelector("#unit").value === "13");
    await page.locator("#restartController").click();
    await page.locator("#cancelRestartController").click();
    assert.equal((await state()).jobs.filter(j => j.type === "controller-restart").length, 0);
    await page.locator("#restartController").click();
    await finished(await submit("#confirmRestartController", "/api/controller/restart"));
    await page.locator("#restartControllerDialog").waitFor({state:"hidden"});
    assert.equal((await state()).profile.unit, 13);
    await page.locator("#quit").click();
    await page.locator("#cancelClose").click();
    await page.locator("#quit").click();
    await page.locator("#keepService").click();
    await page.locator("#closedView").waitFor();
    assert.equal((await state()).controller.firmware, "2.14");
    await page.locator("#reopen").click();
    await page.locator("#quit").click();
    await page.locator("#stopService").click();
    await page.locator("#closedView").waitFor();
    await closed;
    assert.deepEqual(errors, []);
    console.log(JSON.stringify({ engine: name, version: browser.version(), twoFreshReads: true,
      write: [before, target], backupDownloadAfterReload:true, restore:[target,before],
      reload: true, languages: ["de","en"], mobileWidth: 390, chartColors: swatches.length,
      reset: ["history", "all"], firmware: ["3.11", "2.14"], closeChoices: true,
      stickyMenu:true, columns:[2,1], parameterWrite:true, clearJobList:true, deviceSelection:true,
      deviceEditor:true, calendar:true, stationAdoption:true, controllerRestart:true,
      maintenance:true, snapshotDeletion:true, restorePreviewRows:true }));
  } finally {
    try { if (browser) await browser.close(); } finally {
      child.kill();
      await closed.catch(() => {});
      await rm(directory, { recursive: true, force: true });
    }
  }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
