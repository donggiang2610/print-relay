# Relay — chỉ cần làm một lần

**Repo trống?** Mở **`DUA_LEN_GITHUB.txt`** — kéo thả 4 file lên GitHub (hoặc chạy `PUSH_LEN_GITHUB.bat`).

**Mở file `LAY_LINK_RELAY.txt`** — hướng dẫn Render từng bước.

Tóm tắt: đăng ký Render → upload thư mục này lên GitHub → Render Blueprint → **Blueprint Path gõ `render.yaml`** (có dấu chấm) → copy link → dán vào `RelayURL.txt`.

**Lỗi "Blueprint file render.yaml not found"** — ô Blueprint Path đang sai (vd gõ `renderyaml`). Phải là `render.yaml` hoặc `relay_server/render.yaml` nếu file nằm trong thư mục con.

File trong thư mục:

| File | Việc |
|------|------|
| `relay_app.py` | Code relay (Render chạy) |
| `Dockerfile` | Render build từ đây |
| `render.yaml` | Render tự cấu hình |
| `requirements.txt` | Thư viện Python |
| `LAY_LINK_RELAY.txt` | **Đọc file này trước** |
