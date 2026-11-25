// Interim presentation (Parts 1 and 2), Group 7. Built with pptxgenjs on the group's slide design.
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const L = require("react-icons/lu");
const { applyTheme } = require("/root/.claude/skills/synced/d0228fb5-6869-4cd9-9355-1c9c2a02670c_4b4bcf5a-ab1c-4fed-aeb9-6393ae898482/pptx/scripts/apply_theme.js");

const ROOT = path.resolve(__dirname, "../IS_Group7");
const B = path.join(ROOT, "presentation/build");
const p1 = JSON.parse(fs.readFileSync(path.join(ROOT, "report/tables/p1_summary.json")));
const p2 = JSON.parse(fs.readFileSync(path.join(ROOT, "report/tables/p2_summary.json")));
const p4 = JSON.parse(fs.readFileSync(path.join(ROOT, "report/tables/p4_summary.json")));

// ------------------------------------------------------------------ design tokens (from the template)
const NAVY = "003E6B", TEAL = "00799C", SKY = "00ABDA", ICE = "BFE6F3", RUST = "8A3A08";
const INK = "1A1A1A", BODY = "33414F", GREY = "6B7580", CARD = "F4F6F8", LINE = "D5DCE3";
const THEME = {
  name: "Group 7",
  headFontFace: "Arial", bodyFontFace: "Arial",
  colors: { dk1: INK, lt1: "FFFFFF", dk2: NAVY, lt2: CARD, accent1: TEAL, accent2: SKY, accent3: ICE,
            accent4: RUST, accent5: GREY, accent6: BODY, hlink: "0563C1", folHlink: "954F72" },
};
const DATE = "07.12.2026";
const TEAM = ["Khushil Naishadh Dave", "Jithu Kennedy", "Shanmukh Pilla", "Prateek Raj"];
const FOOT = "Job Shop Scheduling · Group 7 · Dave, Kennedy, Pilla, Raj";
const X0 = 2.26, W0 = 10.49; // content column

async function icon(name, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(L[name], { color: "#" + color, size: String(size) }));
  const png = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + png.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5, as the template
  pres.theme = { headFontFace: "Arial", bodyFontFace: "Arial" };
  pres.title = "Job Shop Scheduling - Interim Presentation (Group 7)";
  pres.author = "Group 7";

  // -------------------------------------------------------------- layouts
  pres.defineSlideMaster({
    title: "TITLE",
    background: { color: NAVY },
    objects: [
      { image: { path: path.join(B, "tpl_curve_title.png"), x: 5.28, y: 1.56, w: 8.06, h: 5.94 } },
      { image: { path: path.join(B, "tpl_logo.png"), x: 0.5, y: 0.44, w: 1.72, h: 1.26 } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT",
    background: { color: "FFFFFF" },
    objects: [
      { rect: { x: 0, y: 0, w: 1.58, h: 7.5, fill: { color: NAVY }, line: { type: "none" } } },
      { image: { path: path.join(B, "tpl_curve_side.png"), x: 0, y: 3.26, w: 1.58, h: 4.24 } },
      { image: { path: path.join(B, "tpl_logo.png"), x: 0.27, y: 0.33, w: 1.05, h: 0.76 } },
      { text: { text: FOOT, options: { x: X0, y: 6.83, w: W0, h: 0.26, fontSize: 12, color: GREY, margin: 0, fontFace: "Arial" } } },
      { placeholder: { options: { name: "title", type: "title", x: X0, y: 0.78, w: W0, h: 0.49, fontSize: 30, bold: true, color: NAVY, align: "left", valign: "top", margin: 0, fontFace: "Arial" }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: X0, y: 1.32, w: W0, h: 0.36, fontSize: 20, bold: true, color: INK, align: "left", valign: "top", margin: 0, fontFace: "Arial" }, text: "" } },
    ],
  });

  let page = 1;
  function content(title, subtitle, section) {
    page += 1;
    const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
    s.addText(title, { placeholder: "title" });
    s.addText(subtitle, { placeholder: "body" });
    s.addText([{ text: "Page " + String(page).padStart(2, "0"), options: { breakLine: true } }, { text: DATE }],
      { x: 0.28, y: 6.64, w: 1.24, h: 0.46, fontSize: 12, bold: true, color: "FFFFFF", margin: 0, isTextBox: true, valign: "top" });
    return s;
  }
  // card: light rounded box, optional icon, teal heading, body text
  async function card(s, x, y, w, h, head, body, o = {}) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: o.fill || CARD },
      line: o.border ? { color: LINE, width: 1 } : { type: "none" }, objectName: "card " + head });
    let tx = x + 0.2;
    if (o.icon) {
      s.addImage({ data: await icon(o.icon, o.iconColor || TEAL), x: x + 0.2, y: y + 0.2, w: 0.32, h: 0.32, altText: head });
      tx = x + 0.62;
    }
    s.addText(head, { x: tx, y: y + 0.18, w: x + w - 0.2 - tx, h: 0.36, fontSize: o.headSize || 14, bold: true,
      color: o.headColor || TEAL, isTextBox: true, margin: 0, valign: "middle" });
    if (body) s.addText(body, { x: x + 0.2, y: y + 0.66, w: w - 0.4, h: h - 0.8, fontSize: o.bodySize || 13,
      color: o.bodyColor || BODY, isTextBox: true, margin: 0, valign: "top", paraSpaceAfter: 4 });
  }
  function keyline(s, text, y = 6.05) {
    s.addText(text, { x: X0, y, w: W0, h: 0.4, fontSize: 15, bold: true, color: NAVY, isTextBox: true, margin: 0, valign: "top" });
  }
  const chartText = { valAxisLabelColor: BODY, catAxisLabelColor: BODY, valAxisLabelFontSize: 11, catAxisLabelFontSize: 12,
    valAxisLabelFontFace: "Arial", catAxisLabelFontFace: "Arial", dataLabelFontFace: "Arial", dataLabelColor: BODY,
    valGridLine: { color: "E3E8ED", size: 0.5 }, catGridLine: { style: "none" } };
  const g = (k) => p2[k];

  // ============================================================== 1 title
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "TITLE", sectionTitle: "Opening" });
  s.addImage({ path: path.join(B, "title_gantt.png"), x: 7.25, y: 1.85, w: 5.6, h: 3.5, altText: "Optimal schedule of ft06 as a Gantt chart, makespan 55" });
  s.addText("Job Shop Scheduling: Rules, Schemes and Constraints", { x: 0.67, y: 2.15, w: 6.4, h: 1.15, fontSize: 32, color: "FFFFFF", isTextBox: true, margin: 0, valign: "bottom" });
  s.addText("Interim Presentation · Parts 1 and 2", { x: 0.67, y: 3.48, w: 6.4, h: 0.38, fontSize: 18, bold: true, color: "FFFFFF", isTextBox: true, margin: 0 });
  s.addText([{ text: "Course: ", options: { bold: true } }, { text: "Intelligent Systems" }],
    { x: 0.67, y: 4.08, w: 6.4, h: 0.3, fontSize: 14, color: "FFFFFF", isTextBox: true, margin: 0 });
  s.addText([{ text: "Group 7", options: { bold: true, breakLine: true } }].concat(TEAM.map((t, i) => ({ text: t, options: { breakLine: i < TEAM.length - 1 } }))),
    { x: 0.67, y: 4.55, w: 6.4, h: 1.45, fontSize: 14, color: "FFFFFF", isTextBox: true, margin: 0, valign: "top" });
  s.addText(DATE, { x: 0.67, y: 6.2, w: 6.4, h: 0.34, fontSize: 16, bold: true, color: "FFFFFF", isTextBox: true, margin: 0 });
  s.addNotes("0:20. Introduce the group. Goal of the talk: show Parts 1 and 2 with first results, and get feedback before Parts 3 to 6. The picture is the optimal ft06 schedule our CSP solver proves.");

  // ============================================================== 2 scope
  s = content("Scope and Benchmarks", "One question per method, measured on 82 instances", "Opening");
  const stats = [["82", "benchmark instances, from 6×6 up to 50×10", "LuDatabase"],
                 ["18", "heuristics from 6 rules × 3 generation schemes", "LuLayers"],
                 ["252", "search nodes to prove the ft06 optimum of 55", "LuCircleCheck"],
                 ["1", "shared evaluator that checks every schedule", "LuShieldCheck"]];
  for (let i = 0; i < 4; i++) {
    const x = X0 + i * 2.67, [num, lab, ic] = stats[i];
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.93, w: 2.47, h: 2.0, rectRadius: 0.06, fill: { color: CARD }, line: { type: "none" } });
    s.addImage({ data: await icon(ic, TEAL), x: x + 0.2, y: 2.13, w: 0.32, h: 0.32, altText: ic });
    s.addText(num, { x: x + 0.2, y: 2.5, w: 2.1, h: 0.75, fontSize: 40, bold: true, color: NAVY, isTextBox: true, margin: 0 });
    s.addText(lab, { x: x + 0.2, y: 3.28, w: 2.1, h: 0.55, fontSize: 12, color: BODY, isTextBox: true, margin: 0, valign: "top" });
  }
  s.addText("Core instances for all later parts", { x: X0, y: 4.25, w: W0, h: 0.3, fontSize: 13, bold: true, color: TEAL, isTextBox: true, margin: 0 });
  const trio = [["ft06", "small · 6 × 6", "optimum 55, solved exactly"],
                ["ft10", "medium · 10 × 10", "optimum 930, the classic hard case"],
                ["abz7", "large · 20 × 15", "optimum 656, hard to reach"]];
  trio.forEach(([n, size, note], i) => {
    const x = X0 + i * 3.56;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 4.65, w: 3.36, h: 1.05, rectRadius: 0.06, fill: { color: "FFFFFF" }, line: { color: LINE, width: 1 } });
    s.addText(n, { x: x + 0.2, y: 4.75, w: 1.0, h: 0.85, fontSize: 20, bold: true, color: NAVY, isTextBox: true, margin: 0, valign: "middle" });
    s.addText([{ text: size, options: { bold: true, breakLine: true } }, { text: note }],
      { x: x + 1.15, y: 4.75, w: 2.05, h: 0.85, fontSize: 12, color: BODY, isTextBox: true, margin: 0, valign: "middle" });
  });
  keyline(s, "We report the gap to the best-known solution (JSPLIB), not only raw makespans.");
  s.addNotes("1:00. ft06 can be solved exactly, ft10 is the classic hard 10×10, abz7 is large and hard. We did not use the 30×10 Lawrence instances as 'large', because their optimum equals the machine-load bound, so they do not separate good from bad methods.");

  // ============================================================== 3 architecture
  pres.addSection({ title: "System" });
  s = content("Architecture", "Plug-and-play solvers around one central evaluator", "System");
  s.addImage({ path: path.join(B, "architecture.png"), x: X0, y: 1.93, w: 6.6, h: 3.37, altText: "Module diagram of the jssp package" });
  await card(s, 9.1, 1.93, 3.65, 1.25, "Strategy + registry", "@register(\"name\") adds a solver; CLI and scripts stay unchanged", { icon: "LuPuzzle" });
  await card(s, 9.1, 3.33, 3.65, 1.25, "Central evaluation", "every schedule is checked for feasibility; all objectives in one place", { icon: "LuShieldCheck" });
  await card(s, 9.1, 4.73, 3.65, 1.25, "Flat numpy model", "one integer id per operation; vectorised keys, bounds and selection", { icon: "LuCpu" });
  keyline(s, "No solver can report an infeasible schedule: the evaluator rejects it first.");
  s.addNotes("0:50. Design patterns: Strategy, registry/factory, a light observer (solvers only log a history, plotting reads it later). Feasibility is checked centrally.");

  // ============================================================== 4 rule x scheme
  pres.addSection({ title: "Part 1" });
  s = content("Part 1 · Heuristic Design", "A heuristic is a priority rule plus a generation scheme", "Part 1");
  s.addText("Priority rule: which operation first?", { x: X0, y: 1.93, w: 4.9, h: 0.32, fontSize: 14, bold: true, color: TEAL, isTextBox: true, margin: 0 });
  const rules = [["FIFO", "first come"], ["SPT", "shortest op"], ["EDD", "earliest due"], ["MWKR", "most work left"], ["LPT", "longest op"], ["RANDOM", "baseline"]];
  rules.forEach(([r, d], i) => {
    const x = X0 + (i % 3) * 1.65, y = 2.4 + Math.floor(i / 3) * 1.05;
    const main = i < 3;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 1.5, h: 0.9, rectRadius: 0.06, fill: { color: main ? NAVY : CARD }, line: { type: "none" } });
    s.addText([{ text: r, options: { bold: true, fontSize: 15, breakLine: true } }, { text: d, options: { fontSize: 11 } }],
      { x, y, w: 1.5, h: 0.9, align: "center", valign: "middle", color: main ? "FFFFFF" : BODY, isTextBox: true, margin: 0 });
  });
  s.addText("Dark: required by the task. Light: added as references.", { x: X0, y: 4.55, w: 4.9, h: 0.3, fontSize: 11, color: GREY, isTextBox: true, margin: 0 });
  s.addText("Scheme: which operations may it pick from?", { x: 7.6, y: 1.93, w: 5.15, h: 0.32, fontSize: 14, bold: true, color: TEAL, isTextBox: true, margin: 0 });
  const schemes = [["Order-based", "whole jobs inserted one by one (ISIS style, lecture 3)", "LuListOrdered"],
                   ["Non-delay", "only operations that can start at the earliest possible time", "LuTimer"],
                   ["Active (Giffler–Thompson)", "conflict set on the machine that finishes first; may delay", "LuGitBranch"]];
  for (let i = 0; i < 3; i++) await card(s, 7.6, 2.4 + i * 0.95, 5.15, 0.85, schemes[i][0], null, { icon: schemes[i][2] });
  schemes.forEach(([h, b], i) => s.addText(b, { x: 7.8, y: 2.4 + i * 0.95 + 0.52, w: 4.8, h: 0.28, fontSize: 12, color: BODY, isTextBox: true, margin: 0, valign: "top" }));
  s.addText([{ text: "Due dates are not in the data. ", options: { bold: true } },
             { text: "We set d_j = k_j · (total work of job j) with k_j ~ U(1.2, 2.0), seeded per instance." }],
    { x: X0, y: 5.4, w: W0, h: 0.35, fontSize: 13, color: BODY, isTextBox: true, margin: 0 });
  keyline(s, "6 rules × 3 schemes = 18 heuristics from only 9 components.");
  s.addNotes("1:00. In the literature rule and scheme are usually mixed together. Separating them lets us measure each. Due dates: with a constant factor EDD would be identical to 'shortest total work', so k_j is drawn per job.");

  // ============================================================== 5 chart
  s = content("Part 1 · Results", "The generation scheme matters as much as the rule", "Part 1");
  const H = p1.gap_heatmap, R5 = ["FIFO", "SPT", "EDD", "MWKR", "LPT", "RANDOM"];
  s.addChart(pres.charts.BAR, ["order", "nondelay", "active"].map((sc) => ({
    name: sc === "nondelay" ? "non-delay" : sc === "order" ? "order-based" : "active",
    labels: R5, values: R5.map((r) => Math.round(H[r][sc] * 10) / 10) })), Object.assign({
    x: X0 - 0.1, y: 1.85, w: 6.9, h: 4.1, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
    chartColors: [ICE, SKY, NAVY],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelFormatCode: "0",
    showLegend: true, legendPos: "t", legendFontSize: 12, legendFontFace: "Arial", legendColor: BODY,
    valAxisTitle: "mean gap to BKS (%)", showValAxisTitle: true, valAxisTitleFontSize: 11, valAxisTitleColor: BODY, valAxisTitleFontFace: "Arial",
    valAxisMaxVal: 70 }, chartText));
  await card(s, 9.3, 1.93, 3.45, 1.25, "Non-delay wins", `better than active on 81 of 82 instances for SPT (${H.SPT.nondelay.toFixed(1)} % vs ${H.SPT.active.toFixed(1)} %)`, { icon: "LuTrophy" });
  await card(s, 9.3, 3.33, 3.45, 1.25, "MWKR is the best rule", `${H.MWKR.nondelay.toFixed(1)} % mean gap; best on 41 of 82 instances`, { icon: "LuTarget" });
  await card(s, 9.3, 4.73, 3.45, 1.25, "Order-based is worst", "40–57 % for every rule: whole jobs block machines", { icon: "LuTriangleAlert", iconColor: RUST, headColor: RUST });
  keyline(s, "Active schedules are a good search space, but a bad greedy rule.");
  s.addNotes("1:30. The active scheme lets a rule such as SPT keep a machine idle while it waits for a short operation. Even the best rule/scheme pair per instance still leaves 14.9 % on average, which motivates the search methods of Parts 3 to 5.");

  // ============================================================== 6 insights
  s = content("Part 1 · Insights", "Different rules win different objectives", "Part 1");
  s.addImage({ path: path.join(B, "p1_gantt_ft06.png"), x: X0, y: 1.93, w: 6.6, h: 3.01, altText: "Gantt charts of FIFO, SPT, EDD and MWKR on ft06" });
  s.addText("ft06, non-delay: FIFO 65 · SPT 88 · EDD 83 · MWKR 61 (optimum 55)", { x: X0, y: 5.02, w: 6.6, h: 0.3, fontSize: 12, color: GREY, isTextBox: true, margin: 0 });
  await card(s, 9.1, 1.93, 3.65, 1.25, "Tardiness: EDD", "lowest total tardiness on 55 of 82 instances, SPT on 24", { icon: "LuCalendarClock" });
  await card(s, 9.1, 3.33, 3.65, 1.25, "Makespan: MWKR", "finishes long jobs early, but has the highest tardiness", { icon: "LuHourglass" });
  await card(s, 9.1, 4.73, 3.65, 1.25, "FIFO ignores the scheme", "identical schedules in both G&T schemes on 81 of 82 instances", { icon: "LuScale" });
  keyline(s, `Runtime grows almost linearly (log-log slope ${p1.runtime_slopes.nondelay.toFixed(2)}): at most ${p1.max_runtime_ms.toFixed(0)} ms for 500 operations.`);
  s.addNotes("1:00. FIFO picks the smallest job-ready time. On one machine that is also the smallest earliest start, so it never uses the delay the active scheme allows. Instances with many jobs per machine (n/m ≥ 3) are easier: their optimum is close to the machine-load bound.");

  // ============================================================== 7 CSP model
  pres.addSection({ title: "Part 2" });
  s = content("Part 2 · CSP Model", "Start-time variables and a shrinking deadline", "Part 2");
  const model = [["Variables", "one start time s_o per operation; domain [est_o, lst_o] stored as bounds", "LuVariable"],
                 ["Constraints", "precedence inside a job; no overlap on a machine; deadline s_o + p_o ≤ D", "LuLink"],
                 ["Objective", "solve again with D = best − 1 until infeasible: branch and bound on the makespan", "LuFlag"]];
  for (let i = 0; i < 3; i++) await card(s, X0 + i * 3.56, 1.93, 3.36, 1.75, model[i][0], model[i][1], { icon: model[i][2] });
  s.addText("Two solvers on purpose, same model", { x: X0, y: 3.95, w: W0, h: 0.32, fontSize: 14, bold: true, color: TEAL, isTextBox: true, margin: 0 });
  await card(s, X0, 4.4, 5.1, 1.45, "Textbook backtracking", "MRV variable order, ascending values, forward checking on the bounds: the lecture's generic CSP search", { icon: "LuSearch", fill: "FFFFFF", border: true });
  await card(s, X0 + 5.39, 4.4, 5.1, 1.45, "Active-schedule branch and bound", "branches only on the Giffler–Thompson conflict set, plus a one-machine lower bound", { icon: "LuNetwork", fill: "FFFFFF", border: true });
  keyline(s, "Same variables and constraints, different search space.");
  s.addNotes("1:00. Propagation levels: none (only the partial makespan), fc (job bound and deadline check), full (adds the one-machine bound: earliest start + remaining machine work + shortest tail). Value orders inside the conflict set: lex, SPT, MWKR, min slack.");

  // ============================================================== 8 CSP nodes
  s = content("Part 2 · Exact Search", "Domain knowledge beats generic search on ft06", "Part 2");
  const props = ["none", "fc", "full"];
  const nodeVals = props.map((p) => g(`bnb/${p}/MWKR|ft06`)[1]);
  s.addChart(pres.charts.BAR, [{ name: "search nodes", labels: ["no propagation", "forward checking", "full propagation"], values: nodeVals }], Object.assign({
    x: X0 - 0.1, y: 1.85, w: 6.7, h: 4.1, barDir: "bar", chartColors: [SKY, SKY, NAVY], invertedColors: [SKY], barGapWidthPct: 50,
    valAxisLogScaleBase: 10, showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11, dataLabelFormatCode: "#,##0",
    showLegend: false, showTitle: true, title: "search nodes, active-schedule search (MWKR, ft06, log scale)",
    titleFontSize: 12, titleColor: BODY, titleFontFace: "Arial" }, chartText));
  const full = g("bnb/full/MWKR|ft06"), tb = g("tb/mrv/fc|ft06"), none_ = g("bnb/none/MWKR|ft06");
  await card(s, 9.1, 1.93, 3.65, 1.25, "Optimum 55 proved", `${full[1].toLocaleString("en-US")} nodes, ${full[3]} s with full propagation`, { icon: "LuCircleCheck" });
  await card(s, 9.1, 3.33, 3.65, 1.25, "Without propagation", none_[2] ? `${none_[1].toLocaleString("en-US")} nodes` : `no proof within 60 s (${none_[1].toLocaleString("en-US")} nodes)`, { icon: "LuGauge" });
  await card(s, 9.1, 4.73, 3.65, 1.25, "Textbook backtracking", tb[2] ? `proved after ${tb[1].toLocaleString("en-US")} nodes` : `best ${tb[0]}, no proof within 60 s`, { icon: "LuTriangleAlert", iconColor: RUST, headColor: RUST });
  keyline(s, "The dominance rule removes most of the space; propagation prunes the rest.");
  s.addNotes("1:00. Log scale. The textbook solver uses the same variables and constraints, but tries integer start times one by one, so it gets lost in equivalent schedules.");

  // ============================================================== 9 CSP scaling
  s = content("Part 2 · Scaling", "On larger instances the CSP becomes an anytime method", "Part 2");
  s.addImage({ path: path.join(B, "p2_anytime.png"), x: X0, y: 1.93, w: 6.2, h: 3.84, altText: "Anytime curves of the CSP solver on larger instances" });
  const BKSv = { ft10: 930, la16: 945, abz7: 656 };
  const rows = [["Instance", "best (120 s)", "BKS", "gap"]].concat(["ft10", "la16", "abz7"].map((n) => {
    const v = g(`any/MWKR|${n}`); return [n, String(v[0]), String(BKSv[n]), `${((v[0] / BKSv[n] - 1) * 100).toFixed(1)} %`]; }));
  s.addTable(rows.map((r, i) => r.map((c) => ({ text: c, options: { bold: i === 0, color: i === 0 ? "FFFFFF" : BODY,
    fill: { color: i === 0 ? NAVY : (i % 2 ? CARD : "FFFFFF") } } }))),
    { x: 8.75, y: 1.93, w: 4.0, colW: [1.0, 1.2, 0.8, 1.0], fontSize: 13, fontFace: "Arial", border: { type: "none" }, rowH: 0.42 });
  s.addText("Exact proofs work for 6×6 and the 10×5 Lawrence instances. For 10×10 and larger the solver still improves the heuristic start, but the gap stays large.",
    { x: 8.75, y: 3.85, w: 4.0, h: 1.9, fontSize: 13, color: BODY, isTextBox: true, margin: 0, valign: "top" });
  keyline(s, "This gap is why Parts 3 to 5 turn to local search and metaheuristics.");
  s.addNotes("0:50. 120-second runs with full propagation and MWKR value order.");

  // ============================================================== 10 status
  pres.addSection({ title: "Plans" });
  s = content("Status and Next Steps", "Three phases towards the final report", "Plans");
  const ts = p4["a/TS|ft10"];
  const phases = [["Done", ["Parts 1 and 2 complete, with experiments on all 82 instances", "Parts 3 to 6 implemented and unit-tested"], NAVY, "FFFFFF"],
                  ["First results", [`Tabu search (N5) on ft10: mean ${ts.mean.toFixed(0)}, best ${ts.min.toFixed(0)}`, "Optimum 930, after 60,000 evaluations"], "D9EEF6", NAVY],
                  ["Next", ["Parameter studies for SA, tabu search and GA", "Memetic GA + tabu search as optional Part 6", "Write-up and final presentation"], CARD, NAVY]];
  phases.forEach(([h, items, bg, fg], i) => {
    const x = X0 + i * 3.56;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.93, w: 3.36, h: 0.45, fill: { color: bg }, line: { type: "none" } });
    s.addText(h, { x: x + 0.15, y: 1.93, w: 3.1, h: 0.45, fontSize: 14, bold: true, color: fg, isTextBox: true, margin: 0, valign: "middle" });
    s.addText(items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1 } })),
      { x, y: 2.55, w: 3.36, h: 1.9, fontSize: 13, color: BODY, isTextBox: true, margin: 0, valign: "top", paraSpaceAfter: 6 });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: X0, y: 4.65, w: W0, h: 1.15, rectRadius: 0.06, fill: { color: NAVY }, line: { type: "none" } });
  s.addImage({ data: await icon("LuMessageCircleQuestion", ICE), x: X0 + 0.25, y: 4.85, w: 0.36, h: 0.36, altText: "Questions" });
  s.addText([{ text: "Questions for feedback: ", options: { bold: true } },
             { text: "Is an evaluation budget, instead of wall-clock time, a fair basis for comparing the metaheuristics? Is our generated due-date model acceptable for the tardiness analysis?" }],
    { x: X0 + 0.8, y: 4.8, w: W0 - 1.05, h: 0.9, fontSize: 13, color: "FFFFFF", isTextBox: true, margin: 0, valign: "top" });
  s.addNotes("0:50. Close with the two open questions; we want the instructors' view before the parameter studies.");

  const out = path.join(ROOT, "presentation/Interim_Presentation_Group7.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
})();
