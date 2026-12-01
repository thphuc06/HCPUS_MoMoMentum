/**
 * Dữ liệu dựng của composition YofinaDemo. Giai đoạn 2 (ghép đoạn quay thật) CHỈ sửa tệp này, không sửa component.
 *
 * Đơn vị và quy ước
 * - Thời gian trong cảnh app (`clip.*`, `labels`, `voiceAt`, `nightly.at`) là GIÂY CỦA CLIP NGUỒN (cùng đồng hồ với
 *   `public/rec/scene-<n>.events.json`). Hệ thống tự đổi sang thời gian ra sau khi cắt và tua. Khi chưa có clip, giây nguồn
 *   coi như giây của cảnh.
 * - Toạ độ (`box`, `taps`) là CSS px trên viewport 390×844 của app (clip 780×1688 là DPR 2, chia đôi pixel của clip).
 * - Độ dài mỗi cảnh = lời đọc (public/voice/manifest.json, sinh bởi scripts/tts.mjs) + đệm; clip ngắn hơn thì đứng hình
 *   ở khung cuối, dài hơn thì bị cắt ở cuối cảnh. Muốn cảnh dài hơn lời: `minSeconds` hoặc `holdClip: true`.
 * - Số tiền hiện trên hình dạng `380.000 ₫` (hàm `vnd` ở theme.ts).
 */

export type Box = { x: number; y: number; w: number; h: number };
export type Range = { from: number; to: number };

export type ClipEdit = {
  /** Đường dẫn trong public/, ví dụ "rec/scene-1.mp4". Tệp chưa có thì cảnh hiện ô chờ. */
  src: string;
  /** Các đoạn GIỮ LẠI theo thứ tự (giây nguồn); bỏ trống = từ 0 tới hết cảnh. Phần giữa các đoạn bị cắt. */
  keep?: Range[];
  /** Đoạn tua nhanh (giây nguồn, nằm trong `keep`), hiện nhãn "real agent · sped up ×rate". */
  speed?: (Range & { rate: number })[];
  /** Vòng chạm tại (x, y) CSS px ở giây nguồn `t`. */
  taps?: { t: number; x: number; y: number }[];
  /**
   * Spotlight lên phần tử (CSS px, giây nguồn): tối phần ngoài hộp, khung hồng quanh hộp; màn app không bao giờ zoom.
   * Mỗi lúc chỉ một spotlight; giữ ≥ 1,5 s; đặt lúc màn đứng yên (ngoài đoạn cuộn). `to` bỏ trống = tới hết cảnh.
   * `pad` mặc định 7 px.
   */
  spotlights?: { from: number; to?: number; box: Box; pad?: number }[];
};

/** Nhãn dịch cho chữ tiếng Việt trên màn app, hiện ở cột trái. */
export type Label = { vi: string; en: string; from?: number; to?: number };

/** Thẻ "every night at 2 a.m." của cảnh 8, dựng từ public/rec/nightly.json ở giai đoạn 2. */
export type NightlyStats = {
  /** Số lần chạy gần nhất đã xét (rec/nightly.json), thành công, thất bại. */
  runs: number;
  succeeded: number;
  failed: number;
  /** Lần chạy theo lịch gần nhất, dạng hiển thị ("27/11 02:00"), và thời lượng (giây). */
  latest: string;
  latestSeconds: number;
};

/**
 * Biểu đồ quạt minh họa Monte Carlo ở cột trái (cảnh 1). Thời gian là giây nguồn của clip. Ngày cạn, ngày lương, số ngày
 * trống và số dư lấy từ màn app (REPORT.md cảnh 1, 2); mức chi trung bình theo ngày trong tuần chỉ để vẽ minh họa và được
 * chọn để đường trung vị cạn đúng ngày app báo (scripts/check-fan.mjs kiểm điều này).
 */
export type FanSpec = {
  at: number;
  dryAt: number;
  until: number;
  balance: number;
  days: number;
  /** Chỉ số ngày cạn tính từ hôm nay (0 = hôm nay). */
  dryDay: number;
  emptyDays: number;
  todayLabel: string;
  dryLabel: string;
  paydayLabel: string;
  /** Chi trung bình mỗi ngày, bắt đầu từ hôm nay, lặp theo tuần. */
  dailyMean: number[];
  paths: number;
  seed: number;
};

export type AppScene = {
  kind: "app";
  /** Số cảnh, khớp tiêu đề `## <số> ·` trong narration.md. */
  id: string;
  features: string[];
  title: string;
  clip: ClipEdit;
  labels?: Label[];
  /** Giây nguồn để bắt đầu từng câu lời (theo thứ tự câu trong manifest); bỏ trống = đọc liền nhau. */
  voiceAt?: (number | null)[];
  minSeconds?: number;
  /** true: cảnh dài ít nhất bằng clip đã cắt và tua. */
  holdClip?: boolean;
  /** Biểu đồ quạt minh họa thay cột kể chuyện trong khoảng [at, until]. */
  fan?: FanSpec;
  /** Chỉ cảnh 8: thẻ batch đêm; `stats: null` là chưa có số (giai đoạn 1). */
  nightly?: { at?: number; stats: NightlyStats | null };
};

export type IntroScene = {
  kind: "intro";
  id: string;
  /** Số dư hũ Ăn uống và số ngày tới lương hiện trên hình (khớp lời cảnh 0). */
  balance: number;
  paydayDays: number;
  spends: { label: string; amount: number }[];
};
export type ArchScene = { kind: "arch"; id: string };
export type EndScene = {
  kind: "end";
  id: string;
  title: string;
  tagline: string;
  /** Mã QR và dòng địa chỉ ở thẻ "Try it live". Email và mật khẩu KHÔNG nằm ở đây: lấy từ props `login` lúc render. */
  url: string;
  minSeconds?: number;
};
export type SceneData = IntroScene | AppScene | ArchScene | EndScene;

export const FEATURE_NAMES: Record<string, string> = {
  F1: "Jar forecast",
  F2: "What-if",
  F3: "Check before paying",
  F4: "Resilience & shocks",
  F5: "Adaptive plan",
  F6: "Bring outside data",
  F7: "Proactive brief",
};

const rec = (n: number | string) => `rec/scene-${n}.mp4`;
const tapAt = (t: number, b: Box) => ({ t, x: b.x + b.w / 2, y: b.y + b.h / 2 });

// Giai đoạn 2, bản quay 2 (27/11, cuộn từng bước 30 fps). Mốc lấy từ public/rec/scene-<n>.events.json; hộp spotlight đo
// trên khung hình lúc màn đứng yên. Quy tắc: không tua, không cắt giữa đoạn cuộn {type:"scroll", stepped:true} (kiểm bằng
// scripts/check-edit.mjs); chỉ tua lúc chờ agent, và chỉ kéo chậm (rate < 1) lúc màn đứng yên. Không zoom màn app.
export const SCENES: SceneData[] = [
  {
    kind: "intro",
    id: "0",
    balance: 380000,
    paydayDays: 14,
    spends: [
      { label: "Morning coffee", amount: 45000 },
      { label: "Lunch", amount: 55000 },
      { label: "Ride home", amount: 38000 },
      { label: "Milk tea", amount: 42000 },
      { label: "Dinner with Huy", amount: 200000 },
    ],
  },
  {
    kind: "app",
    id: "1",
    features: ["F1", "F7"],
    title: "Which jar runs dry,\nand when",
    clip: {
      src: rec(1),
      // Lượt quay 01/12 (v41). Tổng quan: cuộn tới thẻ hũ cạn rồi giữ thẻ (màn đứng yên, kéo chậm cho đủ hai câu). Hồ sơ: nhận xét
      // hành vi, giữ khối "Cuối tuần bạn chi 47%" (kéo chậm) rồi cuộn qua các nhận xét còn lại.
      keep: [
        { from: 1.5, to: 9.23 },
        { from: 34.87, to: 41.0 },
      ],
      speed: [
        { from: 4.4, to: 9.2, rate: 0.44 },
        { from: 34.87, to: 36.05, rate: 0.55 },
      ],
      spotlights: [
        { from: 6.8, to: 9.2, box: { x: 24, y: 2, w: 346, h: 166 } },
        { from: 35.0, to: 36.05, box: { x: 16, y: 268, w: 358, h: 282 } },
      ],
    },
    // 21/11/2026 là thứ Bảy: hai ngày cuối tuần chi nhiều hơn (Hồ sơ: chi cuối tuần 47%).
    fan: {
      at: 4.8,
      dryAt: 6.8,
      until: 34.9,
      balance: 380000,
      days: 14,
      dryDay: 2,
      emptyDays: 12,
      todayLabel: "21/11",
      dryLabel: "23/11",
      paydayLabel: "05/12",
      dailyMean: [180000, 180000, 95000, 95000, 95000, 95000, 95000],
      paths: 140,
      seed: 21,
    },
    labels: [
      { vi: "Hũ Ăn uống dự kiến cạn ngày 23/11", en: "Food jar expected to run dry on 23/11", from: 1.5, to: 9.23 },
      { vi: "12 ngày hũ trống trước kỳ lương", en: "12 empty days before payday", from: 4.3, to: 9.23 },
      { vi: "Cạn 23/11 · Lương 05/12", en: "Dry 23/11 · Payday 05/12", from: 4.3, to: 9.23 },
      { vi: "Nhận xét hành vi", en: "Spending habits", from: 34.87, to: 36.05 },
      { vi: "Cuối tuần bạn chi 47% tổng chi", en: "Weekends take 47% of his spending", from: 36.05 },
    ],
  },
  {
    kind: "app",
    id: "2",
    features: ["F3"],
    title: "Ask before\nyou pay",
    clip: {
      src: rec(2),
      // Hết đoạn thì đứng ở khung cuối: thẻ "Dùng tiền hũ Giải trí · Gợi ý · Đủ" và dòng "Hụt: hũ Ăn uống…".
      keep: [{ from: 4.0, to: 16.05 }],
      speed: [{ from: 9.2, to: 12.3, rate: 2 }],
      taps: [tapAt(6.61, { x: 16, y: 780, w: 302, h: 52 }), tapAt(9.05, { x: 326, y: 782, w: 48, h: 48 })],
      spotlights: [
        { from: 13.95, to: 15.05, box: { x: 12, y: 714, w: 352, h: 58 } },
        { from: 15.05, box: { x: 30, y: 274, w: 330, h: 84 } },
      ],
    },
    labels: [
      { vi: "cafe 55k có ổn không", en: "is a 55k coffee okay?", from: 7.1, to: 12.4 },
      { vi: "Hụt", en: "Short", from: 12.4 },
      { vi: "Dùng tiền hũ Giải trí · Gợi ý", en: "Use the entertainment jar · Suggested", from: 12.4 },
      { vi: "Đủ", en: "Enough", from: 12.4 },
    ],
  },
  {
    kind: "app",
    id: "3",
    features: ["F2"],
    title: "What if…\nthen decide",
    clip: {
      src: rec(3),
      // Gõ, chờ; thẻ tác động hiện trong lúc trả lời (thiếu 1.167.673 ₫, chi phí quy năm 18%, phí trễ); tua chờ phần còn lại; bỏ cuộn
      // ngược 32–46,6 s và các đoạn cuộn xuống tới phương án; từ 61,2 (khoảng nghỉ giữa hai đoạn cuộn): câu kết luận "Nên hoãn mua…",
      // một đoạn cuộn trọn, phương án "Gợi ý" ở khoảng nghỉ 64,1–65,2; từ 68,133 (đầu đoạn cuộn): phương án chuyển bù, chọn, thẻ xác nhận, "Không", "Đã hủy".
      keep: [
        { from: 1.0, to: 30.3 },
        { from: 61.2, to: 65.233 },
        { from: 68.133, to: 76.2 },
      ],
      speed: [
        { from: 16.6, to: 18.4, rate: 0.5 },
        { from: 18.4, to: 30.25, rate: 10 },
      ],
      spotlights: [
        { from: 12.4, to: 16.6, box: { x: 28, y: 340, w: 334, h: 100 } },
        { from: 16.6, to: 18.4, box: { x: 20, y: 196, w: 350, h: 134 } },
        { from: 61.2, to: 62.33, box: { x: 16, y: 338, w: 358, h: 118 } },
        { from: 64.1, to: 65.233, box: { x: 30, y: 492, w: 330, h: 202 } },
        { from: 69.95, to: 71.44, box: { x: 32, y: 80, w: 326, h: 318 } },
        { from: 72.77, to: 75.1, box: { x: 16, y: 344, w: 358, h: 390 } },
      ],
      taps: [
        tapAt(2.6, { x: 16, y: 780, w: 302, h: 52 }),
        tapAt(6.42, { x: 326, y: 782, w: 48, h: 48 }),
        tapAt(71.44, { x: 45, y: 341, w: 68, h: 44 }),
        tapAt(75.11, { x: 34, y: 668, w: 322, h: 48 }),
      ],
    },
    labels: [
      { vi: "Ví Trả Sau", en: "Buy now, pay later", from: 3.0, to: 12.0 },
      { vi: "Hũ Nghĩa vụ · Hụt 1.167.673 ₫", en: "Obligations jar · short 1.167.673 ₫", from: 12.0, to: 16.6 },
      { vi: "Chi phí quy ra năm khoảng 18% · trễ hạn thêm từ 115.500 ₫", en: "About 18% a year · late fees from 115.500 ₫", from: 16.6, to: 61.2 },
      { vi: "Hoãn, để dành thêm vào hũ Giải trí · Gợi ý", en: "Wait and save up in the entertainment jar · Suggested", from: 61.2, to: 68.133 },
      { vi: "Chuyển bù từ Dự phòng sang Giải trí · Sát", en: "Top up from the emergency fund · Tight", from: 68.133 },
      { vi: "Dự phòng 2.700.000 → 2.260.000 ₫", en: "Emergency fund 2.700.000 → 2.260.000 ₫", from: 72.77 },
      { vi: "Đã hủy. Chưa có gì được ghi.", en: "Cancelled. Nothing was written.", from: 75.51 },
    ],
  },
  {
    kind: "app",
    id: "4",
    features: ["F4"],
    title: "A shock test,\nscored",
    clip: {
      src: rec(4),
      keep: [{ from: 5.6, to: 14.6 }],
      taps: [tapAt(7.93, { x: 16, y: 565, w: 358, h: 48 })],
      spotlights: [
        { from: 10.0, to: 12.25, box: { x: 96, y: 148, w: 200, h: 140 } },
        { from: 12.25, box: { x: 24, y: 322, w: 345, h: 80 } },
      ],
    },
    labels: [
      { vi: "Điểm chống chịu", en: "Resilience score" },
      { vi: "Mất việc 2 tháng", en: "Lose job for 2 months" },
      { vi: "Trụ được 26 ngày", en: "Holds out 26 days", from: 9.5 },
      { vi: "Yếu", en: "Weak", from: 9.5 },
    ],
  },
  {
    kind: "app",
    id: "5",
    features: ["F5"],
    title: "A plan built\nfrom a goal",
    clip: {
      src: rec(5),
      // Lượt quay lại 02/12 sau bản sửa sinh lại lộ trình. Gõ, agent hỏi mục tiêu thuộc hũ nào, chạm "Du lịch"; tua chờ lộ trình (42 s);
      // bản 3 và một đoạn cuộn qua các bước (trọn); từ 73,37 (cuối đoạn cuộn màn So sánh): chạm "Dùng bản mới", cuộn về đầu, "Đang dùng".
      keep: [
        { from: 5.3, to: 64.45 },
        { from: 73.37, to: 78.6 },
      ],
      speed: [
        { from: 5.6, to: 8.5, rate: 2 },
        { from: 8.7, to: 12.3, rate: 3 },
        { from: 15.9, to: 57.2, rate: 40 },
      ],
      taps: [
        tapAt(5.44, { x: 16, y: 780, w: 302, h: 52 }),
        tapAt(8.58, { x: 326, y: 782, w: 48, h: 48 }),
        tapAt(14.85, { x: 135, y: 479, w: 75, h: 44 }),
        tapAt(73.66, { x: 16, y: 672, w: 120, h: 44 }),
      ],
      spotlights: [
        { from: 13.05, to: 14.85, box: { x: 16, y: 367, w: 358, h: 200 } },
        { from: 61.2, to: 62.9, box: { x: 12, y: 176, w: 366, h: 72 } },
        { from: 76.3, box: { x: 12, y: 84, w: 366, h: 84 } },
      ],
    },
    labels: [
      { vi: "Mình muốn để dành 5 triệu trước Tết", en: "I want to save 5 million before Tet", from: 5.6, to: 13.0 },
      { vi: "Mục tiêu thuộc hũ nào? · Dự phòng · Du lịch", en: "Which jar is this goal for? · Emergency · Travel", from: 13.0, to: 57.2 },
      { vi: "Lộ trình phiên bản 3: 2 giai đoạn, 2 bước", en: "Plan version 3: 2 stages, 2 steps", from: 57.2, to: 73.37 },
      { vi: "Khả thi sau điều chỉnh", en: "Feasible after adjustment", from: 61.2, to: 73.37 },
      { vi: "Dùng bản mới", en: "Adopt the new plan", from: 73.37 },
    ],
  },
  {
    kind: "app",
    id: "6",
    features: ["F5", "F6"],
    title: "The plan adapts\non its own",
    clip: {
      src: rec(6),
      // Lượt quay lại 02/12 (bản sửa giữ mục tiêu Tết khi sinh lại). Nạp sao kê, màn duyệt; xem trước, xác nhận; Nhìn trước tới chip
      // "Có phiên bản mới" (tua lúc chờ); màn So với bản cũ: câu kết luận rồi "Xem cách mình cân nhắc" giữ 4 s; câu hỏi cổ phiếu.
      keep: [
        { from: 12.0, to: 33.09 },
        { from: 52.97, to: 55.3 },
        { from: 67.3, to: 93.6 },
        { from: 99.75, to: 108.36 },
        { from: 122.4, to: 126.6 },
      ],
      speed: [
        { from: 14.7, to: 17.4, rate: 6 },
        { from: 17.4, to: 31.7, rate: 40 },
        { from: 31.8, to: 33.09, rate: 0.7 },
        { from: 68.0, to: 91.0, rate: 20 },
      ],
      taps: [
        tapAt(12.27, { x: 32, y: 282, w: 326, h: 56 }),
        tapAt(16.3, { x: 34, y: 556, w: 20, h: 20 }),
        tapAt(17.22, { x: 34, y: 610, w: 322, h: 48 }),
        tapAt(54.92, { x: 16, y: 626, w: 358, h: 48 }),
        tapAt(103.19, { x: 56, y: 158, w: 180, h: 44 }),
        tapAt(122.6, { x: 326, y: 782, w: 48, h: 48 }),
      ],
      spotlights: [
        { from: 31.8, to: 33.09, box: { x: 16, y: 80, w: 358, h: 180 } },
        { from: 53.13, to: 54.9, box: { x: 26, y: 298, w: 338, h: 124 } },
        { from: 91.73, to: 93.6, box: { x: 16, y: 405, w: 358, h: 144 } },
        { from: 99.83, to: 103.1, box: { x: 16, y: 72, w: 358, h: 146 } },
        { from: 104.26, to: 108.3, box: { x: 16, y: 72, w: 358, h: 442 } },
        { from: 124.3, box: { x: 16, y: 245, w: 358, h: 132 } },
      ],
    },
    labels: [
      { vi: "Tải sao kê CSV", en: "Upload CSV statement", from: 12.0, to: 31.8 },
      { vi: "Đọc được 32 dòng · 32 tự thêm", en: "32 rows read · 32 added automatically", from: 31.8, to: 52.97 },
      { vi: "Xác nhận thêm 32 dòng", en: "Confirm adding 32 rows", from: 52.97, to: 67.3 },
      { vi: "Có phiên bản mới", en: "New version available", from: 67.3, to: 99.75 },
      { vi: "Xem cách mình cân nhắc", en: "See how Yofina weighed it", from: 99.75, to: 104.26 },
      { vi: "Căn cứ: Số dư các hũ · Các khoản đến hạn · Nghĩa vụ trước", en: "Basis: jar balances · upcoming dues · obligations first", from: 104.26, to: 122.4 },
      { vi: "Ngoài phạm vi hiện tại", en: "Outside current scope", from: 124.22 },
    ],
    voiceAt: [null, null, 31.85, 67.4, 99.75, 122.4, null],
  },
  {
    kind: "app",
    id: "7",
    features: ["F6"],
    title: "Receipt in,\npersonal data out",
    clip: {
      src: rec(7),
      keep: [{ from: 5.4, to: 23.7 }],
      speed: [
        { from: 8.2, to: 10.4, rate: 3 },
        { from: 11.4, to: 19.9, rate: 12 },
      ],
      taps: [
        tapAt(5.61, { x: 32, y: 216, w: 326, h: 56 }),
        tapAt(9.62, { x: 34, y: 556, w: 20, h: 20 }),
        tapAt(10.55, { x: 34, y: 610, w: 322, h: 48 }),
      ],
      spotlights: [{ from: 20.1, box: { x: 20, y: 128, w: 350, h: 112 } }],
    },
    labels: [
      { vi: "Chọn ảnh có sẵn", en: "Pick an existing photo", from: 5.4, to: 11.4 },
      { vi: "…tên người khác được che trước khi lưu", en: "…other people's names are masked before saving", from: 8.2, to: 19.9 },
      { vi: "Đã che: tên", en: "Masked: name", from: 20.0 },
      { vi: "Đã che 1 thông tin cá nhân", en: "1 personal detail masked", from: 20.0 },
    ],
  },
  {
    kind: "app",
    id: "8",
    features: [],
    title: "Traceable,\nrefreshed nightly",
    clip: {
      src: rec(8),
      // Chỉ "Chi tiết kỹ thuật · Lượt gọi mô hình": mở "Vì sao", rồi nhảy tới phần chi tiết đã mở (bỏ đoạn Luật đã kiểm).
      keep: [
        { from: 0.9, to: 2.65 },
        { from: 10.41, to: 15.2 },
      ],
      taps: [tapAt(1.29, { x: 283, y: 268, w: 75, h: 44 })],
      spotlights: [{ from: 10.6, box: { x: 16, y: 226, w: 358, h: 130 } }],
    },
    labels: [
      { vi: "Vì sao", en: "Why", from: 0.9, to: 2.65 },
      { vi: "Chi tiết kỹ thuật · Lượt gọi mô hình", en: "Technical details · Model calls", from: 10.41 },
    ],
    // rec/nightly.json (đọc lại 02/12): 10 lần chạy gần nhất (có cả lần chạy tay), 9 thành công, 1 thất bại (24/11 02:00).
    nightly: { stats: { runs: 10, succeeded: 9, failed: 1, latest: "01/12 02:00", latestSeconds: 32.7 } },
  },
  { kind: "arch", id: "9" },
  {
    kind: "end",
    id: "10",
    title: "Yofina Foresight",
    tagline: "See which jar runs dry, before it does.",
    url: "https://main.dcrwn4u7vqklo.amplifyapp.com",
    // Giữ thẻ đăng nhập đủ lâu để quét QR; tổng video vẫn dưới 3:00 (scripts/check-edit.mjs in tổng).
    minSeconds: 6.6,
  },
];
