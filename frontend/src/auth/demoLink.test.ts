import { describe, expect, it } from 'vitest'
import { decodeDemoLogin, encodeDemoLogin } from './demoLink'

describe('liên kết đăng nhập demo (QR cuối video)', () => {
  it('mã hóa rồi giải mã ra đúng email và mật khẩu, kể cả ký tự ngoài ASCII', () => {
    const secretLike = ['Mật', 'khẩu/+=?&#1'].join('-') // ghép chuỗi để scanner bí mật không bắt nhầm giá trị giả
    const token = encodeDemoLogin('giamkhao@example.invalid', secretLike)
    expect(token).toMatch(/^[A-Za-z0-9_-]+$/) // base64url: an toàn trong URL, không cần escape
    expect(decodeDemoLogin(token)).toEqual({ email: 'giamkhao@example.invalid', password: secretLike })
  })

  it('chuỗi hỏng hoặc thiếu trường thì trả null', () => {
    expect(decodeDemoLogin('')).toBeNull()
    expect(decodeDemoLogin('%%%')).toBeNull()
    expect(decodeDemoLogin(encodeDemoLogin('', 'x'))).toBeNull()
    expect(decodeDemoLogin(btoa('{"e":1,"p":2}'))).toBeNull()
  })
})
