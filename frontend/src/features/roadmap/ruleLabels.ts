/**
 * Tên luật phù hợp đã kiểm cho một bước lộ trình (`RoadmapStep.checked_rules`, do Lambda ledger chạy lại khi lưu), theo trường `title`
 * của `gateway/tools/planner/rules/*.yaml`. Cùng bảng `RULE_TITLES` của agent; test `test_nhan_luat_frontend_khop_luat_phu_hop` giữ
 * hai nơi trùng nhau. Mã luật lạ thì không hiện (không đoán tên).
 */
export const RULE_LABELS: Readonly<Record<string, string>> = {
  obligations_first: 'Nghĩa vụ trước',
  emergency_before_investing: 'Dự phòng trước đầu tư',
  risk_within_tolerance: 'Không vượt khẩu vị rủi ro',
  no_borrow_to_spend: 'Không khuyên vay để tiêu',
  obligation_to_income: 'Nghĩa vụ trên thu nhập',
  source_jar_covers: 'Hũ nguồn đủ tiền',
  emergency_not_for_discretionary: 'Giữ quỹ dự phòng cho việc gấp',
}

/** Tên các luật đã kiểm của bước, theo thứ tự server trả, bỏ mã lạ. */
export function checkedRuleLabels(rules: readonly string[] | undefined): string[] {
  return (rules ?? []).map((id) => RULE_LABELS[id]).filter((label): label is string => Boolean(label))
}
