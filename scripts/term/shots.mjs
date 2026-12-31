// Real Chart Terminal screenshots + panel text (GitHub Actions; needs UCS_DASH_TOKEN).
// Usage: node shots.mjs term/requests/<D>.json  ->  term/<D>/*.png + term/<D>/features.json
// Request: {"date":"D", "tools":["Indicators","Replay",...] (optional), "symbol":"NIFTY" (optional)}
import fs from "fs";
import path from "path";
import { chromium } from "playwright";

const req = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const D = req.date;
const dir = `term/${D}`;
fs.mkdirSync(dir, { recursive: true });
const T = process.env.UCS_DASH_TOKEN;
const URL = "https://app.uppercircuitstocks.com/chart-terminal.html" + (req.symbol ? `?symbol=${encodeURIComponent(req.symbol)}` : "");
const TOOLS = req.tools || ["Candles", "Indicators", "Patterns", "Compare", "Replay", "Copilot", "Screener", "Calendar", "Alerts"];
const out = { date: D, url: URL, views: {}, tools: {}, chart_types: [], body_text: "" };

const browser = await chromium.launch();
async function session(name, viewport, mobile) {
  const ctx = await browser.newContext({
    viewport, deviceScaleFactor: mobile ? 1080 / viewport.width : 1.5, isMobile: mobile, hasTouch: mobile, ...(req.block_writes ? { serviceWorkers: "block" } : {}),
    userAgent: mobile ? "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36" : undefined,
  });
  // req.block_writes: nothing done in this throwaway session may reach the account (demo layouts etc.)
  if (req.block_writes) await ctx.route("**/*", (r) => {
    const q = r.request();
    if (["GET", "HEAD", "OPTIONS"].includes(q.method())) return r.fallback();
    (out.blocked = out.blocked || []).push(q.method() + " " + q.url().split("?")[0]);
    return r.abort();
  });
  await ctx.addInitScript((tok) => { try { localStorage.setItem("pt_token", tok); localStorage.setItem("push_asked", "1"); } catch (e) {} }, T);
  const page = await ctx.newPage();
  await page.goto(URL, { waitUntil: "networkidle", timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(8000);
  await page.addStyleTag({ content: "[class*=telegram i],[class*=tg-float i],.uc-help,#uc-help{display:none!important}" }).catch(() => {});
  return { ctx, page };
}

async function clickText(page, label) {
  const cands = page.locator(`button:has-text("${label}"), [role=button]:has-text("${label}"), a:has-text("${label}"), div:text-is("${label}"), span:text-is("${label}")`);
  const n = await cands.count();
  for (let i = 0; i < n; i++) {
    const el = cands.nth(i);
    if (await el.isVisible().catch(() => false)) { await el.click({ timeout: 4000 }).catch(() => {}); return true; }
  }
  return false;
}

// ---- desktop: the main view, then each tool opened in turn
{
  const { ctx, page } = await session("desktop", { width: 1440, height: 900 }, false);
  out.final_url = page.url();
  out.body_text = (await page.evaluate(() => document.body.innerText)).slice(0, 6000);
  await page.screenshot({ path: `${dir}/desktop-main.png` });
  out.views["desktop-main"] = "ok";
  // every control's label/title, so new features can be found
  out.controls = await page.evaluate(() => [...document.querySelectorAll("button,[role=button],[title],[aria-label]")]
    .map((e) => [e.getAttribute("title"), e.getAttribute("aria-label"), (e.innerText || "").trim().slice(0, 40)].filter(Boolean).join(" | "))
    .filter(Boolean)).catch(() => []);
  // optional: click controls by title/aria-label: req.titles = ["Layout", ...]
  for (const t of (req.titles || [])) {
    const el = page.locator(`[title*="${t}" i], [aria-label*="${t}" i]`).first();
    const key = "title-" + t.toLowerCase().replace(/[^a-z0-9]+/g, "-");
    const before = await page.evaluate(() => document.body.innerText);
    const ok = await el.isVisible().catch(() => false);
    if (ok) await el.click({ timeout: 4000 }).catch(() => {});
    await page.waitForTimeout(2500);
    const after = await page.evaluate(() => document.body.innerText);
    if (ok) await page.screenshot({ path: `${dir}/${key}.png` });
    out.tools[key] = { clicked: ok, shot: ok ? `${key}.png` : undefined, panel_text: after.split("\n").filter((l) => l.trim() && !before.includes(l)).slice(0, 300).join("\n").slice(0, 4000) };
    await page.keyboard.press("Escape").catch(() => {});
    await page.waitForTimeout(800);
  }
  // optional click sequences: req.sequences = [{"name":"charts4","steps":[{"title":"Number of charts"},{"text":"4"}]}]
  for (const sq of (req.sequences || [])) {
    const rec = { steps: [] };
    for (const st of sq.steps) {
      let ok = false;
      if (st.title) {
        const el = page.locator(`[title*="${st.title}" i], [aria-label*="${st.title}" i]`).first();
        st.html = await el.evaluate((e) => e.outerHTML.slice(0, 600) + " || parent: " + (e.parentElement ? e.parentElement.outerHTML.slice(0, 300) : "")).catch((e) => "ERR " + e);
        const tag = await el.evaluate((e) => e.tagName).catch(() => "");
        if (tag === "SELECT" && st.value) { await el.selectOption(st.value).catch(() => {}); ok = true; }
        else { await el.scrollIntoViewIfNeeded().catch(() => {}); ok = true; await el.click({ timeout: 4000, force: true }).catch(async () => { ok = await el.evaluate((e) => { e.click(); return true; }).catch(() => false); }); }
      }
      else if (st.text) { const el = page.locator(`button:text-is("${st.text}"), [role=option]:text-is("${st.text}"), [role=menuitem]:text-is("${st.text}"), li:text-is("${st.text}"), div:text-is("${st.text}"), span:text-is("${st.text}")`); const n = await el.count(); for (let i = n - 1; i >= 0; i--) { if (await el.nth(i).isVisible().catch(() => false)) { await el.nth(i).click({ timeout: 4000 }).catch(() => {}); ok = true; break; } } }
      else if (st.js) { st.result = await page.evaluate(st.js).catch((e) => "ERR " + e); ok = !String(st.result).startsWith("ERR"); }
      else if (st.mouse) { await page.mouse.move(st.mouse[0], st.mouse[1]); await page.waitForTimeout(300); await page.mouse.click(st.mouse[0], st.mouse[1]); ok = true; }
      else if (st.select) { for (const sel of await page.locator("select").all()) { const o = await sel.locator("option").allInnerTexts().catch(() => []); if (o.map((x) => x.trim()).includes(st.select)) { await sel.selectOption({ label: st.select }).catch(() => {}); ok = true; break; } } }
      rec.steps.push({ ...st, ok });
      await page.waitForTimeout(st.wait || 2500);
    }
    await page.waitForTimeout(3000);
    rec.shot = `seq-${sq.name}.png`;
    await page.screenshot({ path: `${dir}/${rec.shot}` });
    rec.controls = await page.evaluate(() => [...document.querySelectorAll("[title]")].map((e) => e.getAttribute("title") + " | " + (e.innerText || "").trim().slice(0, 20))).catch(() => []);
    out.sequences = out.sequences || {}; out.sequences[sq.name] = rec;
  }
  for (const t of TOOLS) {
    const before = await page.evaluate(() => document.body.innerText);
    const ok = await clickText(page, t);
    await page.waitForTimeout(2500);
    const after = await page.evaluate(() => document.body.innerText);
    const key = t.toLowerCase().replace(/[^a-z0-9]+/g, "-");
    if (!ok) { out.tools[t] = { clicked: false }; continue; }
    await page.screenshot({ path: `${dir}/tool-${key}.png` });
    // new text that appeared = the panel's contents
    const added = after.split("\n").filter((l) => l.trim() && !before.includes(l)).slice(0, 300).join("\n");
    out.tools[t] = { clicked: true, shot: `tool-${key}.png`, panel_text: added.slice(0, 4000) };
    await page.keyboard.press("Escape").catch(() => {});
    await page.waitForTimeout(800);
  }
  // optional chart views: req.chart_views = [{"interval":"5m","chart_type":"Renko"}, ...]
  for (const v of (req.chart_views || [])) {
    const key = `view-${(v.interval||"").replace(/[^a-z0-9]+/gi,"")}-${(v.chart_type||"").toLowerCase().replace(/[^a-z0-9]+/g,"-")}`;
    const rec = { interval: v.interval, chart_type: v.chart_type };
    if (v.interval) rec.interval_clicked = await clickText(page, v.interval);
    await page.waitForTimeout(2500);
    if (v.chart_type) {
      let picked = false;
      for (const sel of await page.locator("select").all()) {
        const opts = await sel.locator("option").allInnerTexts().catch(() => []);
        if (opts.map((o) => o.trim()).includes(v.chart_type)) { await sel.selectOption({ label: v.chart_type }).catch(() => {}); picked = true; break; }
      }
      if (!picked) { await clickText(page, "Candles"); await page.waitForTimeout(800); picked = await clickText(page, v.chart_type); }
      rec.chart_type_picked = picked;
    }
    await page.waitForTimeout(4000);
    rec.header_text = (await page.evaluate(() => document.body.innerText)).slice(0, 400);
    await page.screenshot({ path: `${dir}/${key}.png` });
    rec.shot = `${key}.png`;
    out.chart_views = out.chart_views || [];
    out.chart_views.push(rec);
  }
  await ctx.close();
}
// ---- phone layout for the reel
{
  const { ctx, page } = await session("mobile", { width: 390, height: 844 }, true);
  await page.screenshot({ path: `${dir}/mobile-main.png` });
  out.views["mobile-main"] = "ok";
  await ctx.close();
}
fs.writeFileSync(`${dir}/features.json`, JSON.stringify(out, null, 1));
await browser.close();
console.log("done", Object.keys(out.tools).length, "tools");
