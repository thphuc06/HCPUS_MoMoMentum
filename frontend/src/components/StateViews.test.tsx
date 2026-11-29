import { act, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { SLOW_START_HINT_MS, SlowStartHint } from './StateViews'

describe('SlowStartHint', () => {
  afterEach(() => vi.useRealTimers())

  it('chưa tới ngưỡng thì không hiện; tới ngưỡng thì báo máy chủ đang khởi động (aria-live)', () => {
    vi.useFakeTimers()
    render(<SlowStartHint />)
    act(() => vi.advanceTimersByTime(SLOW_START_HINT_MS - 1))
    expect(screen.queryByText('Đang đánh thức máy chủ')).toBeNull()
    act(() => vi.advanceTimersByTime(1))
    expect(screen.getByText('Đang đánh thức máy chủ').closest('[aria-live]')).toHaveAttribute('aria-live', 'polite')
    expect(screen.getByText('Lần mở đầu có thể mất khoảng 20 giây.')).toBeInTheDocument()
  })

  it('gỡ trước ngưỡng (tải xong nhanh) thì hẹn giờ bị hủy, không cập nhật sau khi gỡ', () => {
    vi.useFakeTimers()
    const { unmount } = render(<SlowStartHint />)
    unmount()
    expect(vi.getTimerCount()).toBe(0)
  })
})
