import { useState } from 'react'
import { Link, useSearchParams } from 'react-router'
import { useApi } from '@/api/ApiProvider'
import { useApiResource } from '@/api/resource'
import type { RoadmapResponse, RoadmapVersionDecisionRequest } from '@/api/roadmapSchemas'
import { ScreenHeader } from '@/components/ScreenHeader'
import { ReasoningSettled } from '@/chat/ReasoningView'
import { EmptyState, ErrorState, ListSkeleton } from '@/components/StateViews'
import { Button, buttonVariants } from '@/components/ui/button'
import { Roadmap } from '@/features/roadmap/Roadmap'
import { RoadmapDiff } from '@/features/roadmap/RoadmapDiff'
import { KeepPreviousDialog } from '@/features/roadmap/KeepPreviousDialog'
import { useRoadmapMutation } from '@/features/roadmap/useStepDecision'
import { RoadmapVersion } from '@/contracts/blocks'

/** `?from=&to=` (mở từ danh sách phiên bản của trang Lộ trình); vắng hoặc sai thì để server chọn (bản đề xuất so với bản nó dựa vào). */
function versionParam(raw: string | null): number | undefined {
  const r = RoadmapVersion.safeParse(raw === null ? undefined : Number(raw))
  return r.success ? r.data : undefined
}

export function RoadmapComparePage() {
  const api = useApi()
  const [search] = useSearchParams()
  const from = versionParam(search.get('from'))
  const to = versionParam(search.get('to'))
  const diff = useApiResource((api) => api.getRoadmapDiff({ from_version: from, to_version: to }), [from, to])
  const [result, setResult] = useState<RoadmapResponse | null>(null)
  // "Giữ bản cũ" mở hộp hỏi lý do trước khi gửi; xung đột thì đóng hộp để trang báo lỗi và tải lại so sánh.
  const [asking, setAsking] = useState(false)
  const mutation = useRoadmapMutation(() => {
    setAsking(false)
    return diff.reload()
  })
  const missing = diff.error?.code === 'ROADMAP_NOT_FOUND'
  const data = missing ? null : diff.data?.data
  // Lập luận của bản mới (#66): đọc đúng `to_version` của so sánh. Lỗi hoặc bản không có lập luận thì màn so sánh vẫn đủ, chỉ không
  // có khối lời khuyên (không báo lỗi riêng: so sánh và nút quyết định mới là việc chính của màn).
  const toVersion = data?.to_version
  // chỉ gọi khi đã có so sánh (`enabled`), nên `toVersion` có giá trị
  const target = useApiResource((api) => api.getRoadmap({ version: toVersion! }), [toVersion], toVersion !== undefined)
  const reasoning = target.data?.data.reasoning
  const enabled = !!data?.can_adopt && diff.status === 'ready' && !diff.refreshing && !mutation.working

  const decide = (decision: RoadmapVersionDecisionRequest['decision'], reason?: string) => {
    if (!enabled || !data) return
    void mutation.run(() => api.decideRoadmapVersion(data.to_version, { decision, ...(reason && { reason }) }), (block) => {
      setAsking(false)
      setResult(block)
    })
  }
  const askKeepPrevious = () => {
    if (!enabled) return
    mutation.clearError()
    setAsking(true)
  }

  return (
    <>
      <ScreenHeader title="So với bản cũ" backTo="/roadmap" />
      <div className="space-y-3 px-4 pb-8">
        {result ? (
          <>
            <Roadmap data={result.data} />
            <Link to="/roadmap" className={buttonVariants({ className: 'w-full' })}>Về lộ trình đang dùng</Link>
          </>
        ) : (
          <>
            {diff.status === 'loading' && <ListSkeleton rows={2} label="Đang tải so sánh lộ trình" />}
            {missing && <EmptyState title="Chưa có bản để so sánh" message="Quay lại lộ trình để xem phiên bản hiện tại." />}
            {diff.error && !missing && <ErrorState error={diff.error} title="Chưa tải được so sánh" onRetry={() => void diff.reload()} />}
            {mutation.error && !asking && <ErrorState error={mutation.error} title="Chưa lưu được lựa chọn" />}
            {data && (
              <>
                {reasoning && <ReasoningSettled data={reasoning} />}
                <RoadmapDiff data={data} />
                <div className="flex flex-wrap gap-2">
                  <Button type="button" size="sm" disabled={!enabled} onClick={() => decide('adopt')}>Dùng bản mới</Button>
                  <Button type="button" size="sm" variant="outline" disabled={!enabled} onClick={askKeepPrevious}>Giữ bản cũ</Button>
                </div>
                {asking && (
                  <KeepPreviousDialog
                    fromVersion={data.from_version}
                    toVersion={data.to_version}
                    working={mutation.working}
                    error={mutation.error}
                    onClose={() => setAsking(false)}
                    onKeep={(reason) => decide('keep_previous', reason)}
                  />
                )}
              </>
            )}
          </>
        )}
      </div>
    </>
  )
}
