// Dữ liệu cột kể chuyện (StoryPanel.tsx); file .ts để scripts/audio-plan.mjs đặt SFX theo cùng mốc.

/**
 * Một nhịp kể chuyện ở cột trái (giây nguồn `at`). `count`: hero có "{n}", số chạy từ `from` tới `to` (đếm lên hoặc
 * xuống) với `digits` chữ số thập phân. `fly`: một khung sáng bay từ spotlight đang mở trên màn app sang hero, để mắt
 * người xem đi theo con số từ app sang tiêu đề.
 */
export type Beat = {
  at: number;
  eyebrow: string;
  hero: string;
  detail: string;
  tone?: string;
  count?: { from: number; to: number; digits?: number };
  fly?: boolean;
};
export const beats: Record<string, Beat[]> = {
  "1": [
    { at: 1.5, eyebrow: "THE QUESTION", hero: "Will it last?", detail: "Minh checks the days ahead, jar by jar." },
    { at: 6.8, eyebrow: "THE GAP", hero: "12 days short", detail: "Food runs dry on 23 Nov. Payday is 5 Dec.", tone: "#ff9eb8" },
    { at: 35.0, eyebrow: "HIS HABITS", hero: "{n}% on weekends", count: { from: 0, to: 47 }, fly: true, detail: "Yofina knows his spending rhythm, so it can suggest what to do next." },
  ],
  "2": [
    { at: 4, eyebrow: "A SMALL DECISION", hero: "A 55k coffee?", detail: "Minh asks before spending." },
    { at: 15.05, eyebrow: "A CLEARER CHOICE", hero: "Choose the right jar", detail: "Entertainment can cover it. Food is already short.", tone: "#9be7c2" },
  ],
  "3": [
    { at: 1, eyebrow: "THE TEMPTATION", hero: "Buy now…", detail: "Headphones today. A bill on payday." },
    { at: 12.4, eyebrow: "THE CONSEQUENCE", hero: "{n}m short", count: { from: 0, to: 1.17, digits: 2 }, fly: true, detail: "The obligations jar cannot cover the projected bill.", tone: "#ff9eb8" },
    { at: 16.6, eyebrow: "THE REAL COST", hero: "≈{n}% a year", count: { from: 0, to: 18 }, fly: true, detail: "Late fees start at 115.500 ₫ if he misses the date.", tone: "#ff9eb8" },
    { at: 61.2, eyebrow: "THE TRADE-OFF", hero: "Wait, or use the buffer?", detail: "Minh can compare the impact before choosing." },
    { at: 72.77, eyebrow: "THE CONTROL", hero: "Minh decides", detail: "Nothing moves without his confirmation.", tone: "#9be7c2" },
  ],
  "4": [
    { at: 5.6, eyebrow: "A HARDER QUESTION", hero: "Two months without work?", detail: "Test a shock before it happens." },
    { at: 10.0, eyebrow: "RESILIENCE SCORE", hero: "{n} / 100", count: { from: 29, to: 12 }, fly: true, detail: "Two months without income: down 17 points.", tone: "#ff9eb8" },
    { at: 12.25, eyebrow: "THE RESULT", hero: "{n} days", count: { from: 0, to: 26 }, fly: true, detail: "Estimated runway. Resilience falls from 29 to 12.", tone: "#ff9eb8" },
  ],
  "5": [
    { at: 8.4, eyebrow: "ONE GOAL", hero: "5 million before Tet", detail: "Turn an intention into a plan." },
    { at: 58.8, eyebrow: "WHY EACH STEP", hero: "Every step, with its basis", detail: "Yofina shows how it weighed his jars, dues and goal." },
    { at: 68.7, eyebrow: "A PATH FORWARD", hero: "3 stages. 4 steps.", detail: "A linear optimizer keeps essentials covered." },
    { at: 89.78, eyebrow: "HIS CHOICE", hero: "Ready to adopt", detail: "Yofina proposes the plan. Minh chooses to use it.", tone: "#9be7c2" },
  ],
  "6": [
    { at: 12.0, eyebrow: "THEN LIFE CHANGES", hero: "More meals out", detail: "Two weeks of spending outside the wallet." },
    { at: 31.58, eyebrow: "NEW EVIDENCE", hero: "{n} transactions", count: { from: 0, to: 32 }, fly: true, detail: "Minh reviews the statement before adding it." },
    { at: 88.56, eyebrow: "A NEW PROPOSAL", hero: "The plan changes too", detail: "Compare the new version and see why it changed.", tone: "#9be7c2" },
    { at: 96.55, eyebrow: "WHAT CHANGED", hero: "Food jar first", detail: "The Tet goal stays, now running late." },
    { at: 115.9, eyebrow: "A CLEAR BOUNDARY", hero: "Spending guidance", detail: "Stock-picking advice stays outside its scope." },
  ],
  "7": [
    { at: 5.5, eyebrow: "ONE MORE WAY IN", hero: "A receipt is enough", detail: "Bring outside spending into the picture." },
    { at: 20.1, eyebrow: "PRIVACY FIRST", hero: "Names masked", detail: "Personal details are masked before saving.", tone: "#9be7c2" },
  ],
};

export const storyTitles: Record<string, string> = {
  "1": "Payday is still\n14 days away.", "2": "Small spend.\nBetter decision.",
  "3": "What happens\non payday?", "4": "How long could\nMinh hold out?",
  "5": "Give his goal\na way forward.", "6": "Life changes.\nHis plan should too.",
  "7": "More context.\nLess exposed.", "8": "Traceable,\nrefreshed nightly.",
};

