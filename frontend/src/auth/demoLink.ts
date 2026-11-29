// Liên kết đăng nhập demo cho mã QR cuối video nộp bài: `/#/login?demo=<token>`, token là base64url của
// {"e": email, "p": mật khẩu}. Router dùng hash nên cả phần này nằm sau dấu `#`: trình duyệt không gửi lên máy chủ
// (không vào log Amplify/CloudFront, không đi theo Referer). Base64url chỉ để URL gọn, không phải mã hóa bảo mật: chỉ dùng
// cho tài khoản demo vốn đã in mật khẩu trên video. Không có mật khẩu nào trong mã hay bundle; LoginPage xóa tham số ngay
// khi đọc. video/src/demo/EndScene.tsx sinh token cùng định dạng.

const toBase64Url = (bytes: Uint8Array) =>
  btoa(String.fromCharCode(...bytes))
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=+$/, '')

export function encodeDemoLogin(email: string, password: string): string {
  return toBase64Url(new TextEncoder().encode(JSON.stringify({ e: email, p: password })))
}

export function decodeDemoLogin(token: string): { email: string; password: string } | null {
  try {
    const b64 = token.replace(/-/g, '+').replace(/_/g, '/')
    const bin = atob(b64 + '='.repeat((4 - (b64.length % 4)) % 4))
    const data: unknown = JSON.parse(new TextDecoder().decode(Uint8Array.from(bin, (ch) => ch.charCodeAt(0))))
    if (!data || typeof data !== 'object') return null
    const { e, p } = data as Record<string, unknown>
    if (typeof e !== 'string' || typeof p !== 'string' || !e.trim() || !p) return null
    return { email: e.trim(), password: p }
  } catch {
    return null
  }
}
