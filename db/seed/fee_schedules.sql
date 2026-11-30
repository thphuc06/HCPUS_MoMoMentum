-- Seed biểu phí có cấu trúc của sản phẩm trả sau mô phỏng ("Trả sau (mô phỏng)", mã bnpl_sim).
--
-- Các khoản phí có nguồn công khai; nghĩa vụ lưu fee_schedule_id của dòng đã áp dụng.
-- Nạp bằng scripts/migrate.py --seed; các dòng có thể nạp lại.
-- Nguồn biểu phí chính thức: https://www.momo.vn/vi-tra-sau, hiệu lực 01/04/2026.
-- Quy ước mô phỏng #52: ngày 14 thuộc bậc 10–14, từ ngày 15 thuộc bậc cuối.
-- FAQ https://www.momo.vn/hoi-dap/phi-cham-tra-vi-tra-sau ghi chồng lấn ngày 14;
-- bảng sản phẩm và issue #52 xác định ranh giới 15 ngày.
INSERT INTO fee_schedules (
  product_code, product_label, fee_type, amount_vnd, rate_percent, period, condition_code, condition_note,
  source_name, source_url, effective_from, effective_to
) VALUES
(
  'bnpl_sim', 'Trả sau (mô phỏng)', 'monthly_service_fee', 33000, NULL, 'per_month', 'month_has_transaction',
  'Tính một lần trong tháng nếu tháng đó có ít nhất một giao dịch bằng hạn mức.',
  'Biểu phí công khai của sản phẩm trả sau, dùng làm ví dụ cho sản phẩm mô phỏng',
  'https://www.momo.vn/vi-tra-sau', DATE '2026-03-31', NULL
),
  ('bnpl_sim', 'Trả sau (mô phỏng)', 'late_01_04', NULL, 5.25, 'once', 'overdue', '1–4 ngày', 'Biểu phí công khai của sản phẩm trả sau', 'https://www.momo.vn/vi-tra-sau', DATE '2026-04-01', NULL),
  ('bnpl_sim', 'Trả sau (mô phỏng)', 'late_05_09', NULL, 10.5, 'once', 'overdue', '5–9 ngày', 'Biểu phí công khai của sản phẩm trả sau', 'https://www.momo.vn/vi-tra-sau', DATE '2026-04-01', NULL),
  ('bnpl_sim', 'Trả sau (mô phỏng)', 'late_10_14', NULL, 15.75, 'once', 'overdue', '10–14 ngày', 'Biểu phí công khai của sản phẩm trả sau', 'https://www.momo.vn/vi-tra-sau', DATE '2026-04-01', NULL),
  ('bnpl_sim', 'Trả sau (mô phỏng)', 'late_15_plus', NULL, 21, 'once', 'overdue', 'từ 15 ngày', 'Biểu phí công khai của sản phẩm trả sau', 'https://www.momo.vn/vi-tra-sau', DATE '2026-04-01', NULL)
ON CONFLICT (product_code, fee_type, effective_from) DO UPDATE SET
  product_label = EXCLUDED.product_label, amount_vnd = EXCLUDED.amount_vnd, rate_percent = EXCLUDED.rate_percent,
  period = EXCLUDED.period, condition_code = EXCLUDED.condition_code, condition_note = EXCLUDED.condition_note,
  source_name = EXCLUDED.source_name, source_url = EXCLUDED.source_url, effective_to = EXCLUDED.effective_to;
