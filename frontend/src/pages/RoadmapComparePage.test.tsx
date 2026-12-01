import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { ERROR_MESSAGES } from '@/api/errors'
import { RoadmapDiffResponse, RoadmapResponse } from '@/api/roadmapSchemas'
import { restFixture, validBlock } from '@/test/fixtures'
import { backend, bodyOf, callsTo, json, mountApp } from '@/test/mountApp'

const diff = RoadmapDiffResponse.parse(restFixture('RoadmapDiffResponse.v2_v3'))
const proposed = RoadmapResponse.parse(restFixture('RoadmapResponse.minh_v3'))
const active = RoadmapResponse.parse(validBlock('roadmap.active_edited'))
const versions = restFixture('RoadmapVersionsResponse.minh')
const path = `/roadmap/versions/${diff.data.to_version}/decision`

describe('so với bản cũ', () => {
  afterEach(() => vi.unstubAllGlobals())

  it('hiện lập luận của bản mới (to_version) ngay trên màn so sánh, mở được "Xem cách mình cân nhắc"', async () => {
    const user = userEvent.setup()
    const reasoning = proposed.data.reasoning!
    const { calls } = mountApp(backend({ 'GET /roadmap/diff': diff, 'GET /roadmap': proposed }), '/roadmap/compare')
    expect(await screen.findByTestId('reasoning-conclusion')).toHaveTextContent(reasoning.conclusion!.text)
    await user.click(screen.getByRole('button', { name: 'Xem cách mình cân nhắc' }))
    for (const step of reasoning.steps) expect(screen.getByText(step.seen)).toBeVisible()
    expect(callsTo(calls, 'GET', '/roadmap').map(({ url }) => new URL(url).search)).toEqual([`?version=${diff.data.to_version}`])
    // nút quyết định vẫn như cũ
    expect(screen.getByRole('button', { name: 'Dùng bản mới' })).toBeEnabled()
  })

  it.each([
    ['bản mới không có lập luận', () => { const b = structuredClone(proposed); delete b.data.reasoning; return b }],
    ['đọc bản mới lỗi', () => json(500, { error: { code: 'INTERNAL' } })],
  ])('%s: màn so sánh vẫn đủ, không có khối lời khuyên', async (_case, reply) => {
    mountApp(backend({ 'GET /roadmap/diff': diff, 'GET /roadmap': reply() }), '/roadmap/compare')
    expect(await screen.findByRole('heading', { name: 'So sánh lộ trình · Bản 2 → 3' })).toBeVisible()
    expect(await screen.findByRole('button', { name: 'Dùng bản mới' })).toBeEnabled()
    await new Promise((r) => setTimeout(r, 50))
    expect(screen.queryByTestId('reasoning-conclusion')).toBeNull()
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('gửi adopt và hiển thị khối server trả về', async () => {
    const user = userEvent.setup()
    const block = { ...proposed, data: { ...proposed.data, status: 'active' as const } }
    const { calls } = mountApp(backend({
      'GET /roadmap': active,
      'GET /roadmap/versions': versions,
      'GET /roadmap/diff': diff,
      [`POST ${path}`]: block,
    }), '/roadmap')
    await user.click(await screen.findByRole('link', { name: 'Có phiên bản mới' }))
    expect(await screen.findByRole('heading', { name: 'So sánh lộ trình · Bản 2 → 3' })).toBeVisible()
    expect(screen.getByText(diff.data.reason.text)).toBeVisible()
    await user.click(screen.getByRole('button', { name: 'Dùng bản mới' }))
    expect(await screen.findByRole('heading', { name: 'Lộ trình · Phiên bản 3' })).toBeVisible()
    expect(screen.getByText('Đang dùng')).toBeVisible()
    expect(callsTo(calls, 'POST', path).map(bodyOf)).toEqual([restFixture('RoadmapVersionDecisionRequest.adopt')])
  })

  it.each([
    ['để trống lý do', 'keep_previous'],
    ['có lý do', 'keep_previous_reason'],
  ] as const)('Giữ bản cũ hỏi một câu lý do tùy chọn rồi gửi: %s', async (_case, fixture) => {
    const user = userEvent.setup()
    const request = restFixture(`RoadmapVersionDecisionRequest.${fixture}`)
    const block = { ...proposed, data: { ...proposed.data, status: 'discarded' as const } }
    const { calls } = mountApp(backend({ 'GET /roadmap/diff': diff, [`POST ${path}`]: block }), '/roadmap/compare')
    await user.click(await screen.findByRole('button', { name: 'Giữ bản cũ' }))
    const dialog = within(await screen.findByRole('alertdialog', { name: 'Giữ bản cũ' }))
    expect(callsTo(calls, 'POST', path)).toHaveLength(0) // chưa gửi khi mới hỏi
    if (request.reason) await user.type(dialog.getByRole('textbox', { name: /Vì sao bạn giữ bản cũ/ }), String(request.reason))
    await user.click(dialog.getByRole('button', { name: 'Giữ bản cũ' }))
    expect(await screen.findByRole('heading', { name: 'Lộ trình · Phiên bản 3' })).toBeVisible()
    expect(screen.getByText('Đã bỏ')).toBeVisible()
    expect(callsTo(calls, 'POST', path).map(bodyOf)).toEqual([request])
  })

  it('tắt cả hai nút khi can_adopt=false', async () => {
    const { calls } = mountApp(backend({
      'GET /roadmap/diff': { ...diff, data: { ...diff.data, can_adopt: false, to_status: 'active' } },
    }), '/roadmap/compare')
    expect(await screen.findByRole('button', { name: 'Dùng bản mới' })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Giữ bản cũ' })).toBeDisabled()
    expect(callsTo(calls, 'POST', path)).toHaveLength(0)
  })

  it('tải lại diff và báo phiên bản đã thay đổi khi có xung đột', async () => {
    let current = diff
    const { calls } = mountApp(backend({
      'GET /roadmap/diff': () => current,
      [`POST ${path}`]: () => {
        current = { ...diff, data: { ...diff.data, can_adopt: false, to_status: 'active' } }
        return json(409, { error: { code: 'ROADMAP_VERSION_CONFLICT' } })
      },
    }), '/roadmap/compare')
    await userEvent.click(await screen.findByRole('button', { name: 'Dùng bản mới' }))
    expect(await screen.findByRole('alert')).toHaveTextContent(ERROR_MESSAGES.ROADMAP_VERSION_CONFLICT)
    expect(await screen.findByText('Bản mới hiện không thể chọn.')).toBeVisible()
    expect(callsTo(calls, 'GET', '/roadmap/diff')).toHaveLength(2)
  })
})
