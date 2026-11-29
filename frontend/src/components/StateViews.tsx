import { useEffect, useState, type ReactNode } from 'react'
import { RotateCw } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import type { ApiError } from '@/api/errors'

/** Trạng thái lỗi: thông báo tiếng Việt của mã lỗi + nút Thử lại (không ẩn lỗi, không số giả). */
export function ErrorState({ error, title = 'Chưa tải được dữ liệu', onRetry, className }: { error: ApiError; title?: string; onRetry?: () => void; className?: string }) {
  return (
    <div role="alert" data-state="error" className={className}>
      <div className="rounded-card bg-bad-bg p-4 text-bad-fg">
        <p className="text-subtitle font-semibold">{title}</p>
        <p className="mt-1 text-small text-ink">{error.message}</p>
        {error.traceId && <p className="mt-1 text-note text-ink-2">Mã theo dõi: {error.traceId}</p>}
        {onRetry && (
          <Button type="button" variant="soft" size="sm" className="mt-3 bg-surface" onClick={onRetry}>
            <RotateCw className="size-4" aria-hidden />
            Thử lại
          </Button>
        )}
      </div>
    </div>
  )
}

/** Trạng thái rỗng nói thật (không dữ liệu giả), có thể kèm hành động. */
export function EmptyState({ title, message, action, className }: { title: string; message: string; action?: ReactNode; className?: string }) {
  return (
    <div data-state="empty" className={`rounded-card bg-surface px-6 py-8 text-center shadow-card ${className ?? ''}`}>
      <h2 className="text-subtitle font-semibold text-ink">{title}</h2>
      <p className="mx-auto mt-1 max-w-[280px] text-small text-ink-2">{message}</p>
      {action && <div className="mt-4 flex justify-center">{action}</div>}
    </div>
  )
}

/** Khung chờ cho một danh sách thẻ (có aria-busy để đọc màn hình hiểu đang tải). */
export function ListSkeleton({ rows = 4, label = 'Đang tải', rowClass = 'h-[72px]' }: { rows?: number; label?: string; rowClass?: string }) {
  return (
    <div role="status" aria-busy="true" aria-label={label} data-state="loading" className="space-y-3 px-4">
      {Array.from({ length: rows }, (_, i) => (
        <Skeleton key={i} className={`${rowClass} w-full rounded-card`} />
      ))}
    </div>
  )
}

/** Sau ngưỡng này mà lần tải đầu chưa xong thì gần như chắc là Aurora đang ngủ (min 0 ACU, tự ngủ sau 10 phút rảnh). */
export const SLOW_START_HINT_MS = 4_000

/**
 * Dòng báo "máy chủ đang khởi động" khi khung chờ kéo dài: lần gọi đầu sau lúc DB ngủ mất khoảng 18 đến 20 giây (đo 29/11
 * qua log Lambda), nên người dùng cần biết app không treo. Chỉ hiện sau SLOW_START_HINT_MS; tải nhanh thì không thấy.
 */
export function SlowStartHint({ className }: { className?: string }) {
  const [show, setShow] = useState(false)
  useEffect(() => {
    const t = setTimeout(() => setShow(true), SLOW_START_HINT_MS)
    return () => clearTimeout(t)
  }, [])
  if (!show) return null
  return (
    <div aria-live="polite" className={`flex items-center gap-3 rounded-card bg-surface-2 px-4 py-3 ${className ?? ''}`}>
      <RotateCw className="size-5 shrink-0 animate-spin text-brand-text" aria-hidden />
      <div>
        <p className="text-small font-semibold text-ink">Đang đánh thức máy chủ</p>
        <p className="text-small text-ink-2">Lần mở đầu có thể mất khoảng 20 giây.</p>
      </div>
    </div>
  )
}
