# Báo cáo kỹ thuật

## AntiGravity IDE – Bài toán Workspace Isolation & Giải pháp Symlink

---

## 1. Bối cảnh

AntiGravity IDE hỗ trợ chạy bằng CLI với cú pháp:

```
antigravity <path>
```

IDE cho phép mở **nhiều cửa sổ song song**, với điều kiện **mỗi cửa sổ sử dụng một PATH workspace khác nhau**. Nếu cùng PATH, IDE sẽ reuse lại cửa sổ hiện có.

Trong quá trình xây dựng mô hình **multi-agent / leader–client**, người dùng cần mỗi agent IDE:

* Làm việc trong thư mục riêng (AGENT_A, AGENT_B, …)
* Nhưng **vẫn đọc được toàn bộ project code dùng chung**

---

## 2. Bài toán kỹ thuật

### 2.1 Cấu trúc mong muốn

```
D:\WORK\
  ├─ AGENT_A\
  ├─ AGENT_B\
  ├─ AGENT_C\
  └─ COMMON / PROJECT_CODE
```

### 2.2 Hành vi thực tế của AntiGravity IDE

Khi mở IDE với workspace:

```
antigravity D:\WORK\AGENT_A
```

IDE áp dụng **workspace sandbox**:

* Agent **chỉ có quyền đọc trong workspace root**
* **Không thể truy cập thư mục cha** (`D:\WORK`)

Hệ quả:

* Agent A không đọc được code của Agent B
* Không chia sẻ được COMMON / PROJECT_CODE
* Teamwork giữa các IDE client bị phá vỡ

### 2.3 Tóm tắt vấn đề cốt lõi

* IDE cho phép nhiều cửa sổ
* Nhưng **workspace root = security / context boundary**
* Các agent bị cô lập filesystem-level

---

## 3. Yêu cầu đặt ra

Giải pháp cần thỏa mãn:

* Không thao tác thủ công
* Không hack nội bộ IDE
* Cho phép mở nhiều IDE window
* Mỗi agent có workspace riêng
* Tất cả agent **nhìn thấy cùng project code gốc**

---

## 4. Giải pháp được lựa chọn – Symlink Workspace Overlay

### 4.1 Ý tưởng chính

Tạo **workspace ảo khác PATH nhưng cùng trỏ về một project code thật**, bằng cách sử dụng **directory symlink**.

AntiGravity IDE phân biệt workspace theo **PATH string**, trong khi filesystem resolve symlink về cùng nguồn dữ liệu.

---

### 4.2 Cấu trúc triển khai

#### Source of Truth (code thật)

```
D:\WORK\
  ├─ AGENT_A\
  ├─ AGENT_B\
  ├─ COMMON
```

#### Workspace ảo cho từng agent

```
D:\TEMP\
  ├─ WP_A\
  │   └─ WORK  -> (SYMLINK) -> D:\WORK
  ├─ WP_B\
  │   └─ WORK  -> (SYMLINK) -> D:\WORK
```

---

### 4.3 Tạo symlink (Windows)

```bat
mklink /D D:\TEMP\WP_A\WORK D:\WORK
mklink /D D:\TEMP\WP_B\WORK D:\WORK
```

---

### 4.4 Mở IDE

```bat
antigravity D:\TEMP\WP_A\WORK
antigravity D:\TEMP\WP_B\WORK
```

Kết quả:

* Mỗi IDE window có workspace PATH khác nhau
* Không bị merge cửa sổ
* Agent **nhìn thấy toàn bộ D:\WORK**

Sau khi mở, agent tự focus vào thư mục làm việc logic:

```
WORK\AGENT_A
```

Nhưng vẫn đọc được:

```
WORK\AGENT_B
WORK\COMMON
```

---

## 5. Lợi ích của giải pháp

| Tiêu chí                      | Đáp ứng |
| ----------------------------- | ------- |
| Multi IDE window              | ✅       |
| Shared project code           | ✅       |
| Agent isolation logic-level   | ✅       |
| Không hack IDE                | ✅       |
| Không phụ thuộc config nội bộ | ✅       |
| Scale N agent                 | ✅       |

---

## 6. Lưu ý kỹ thuật

* Nên dùng `mklink /D` (directory symlink)
* Không init Git trong `D:\TEMP`
* Git root đặt tại `D:\WORK`
* Có thể cleanup `D:\TEMP` mỗi session
* Nếu IDE file watcher double reload, ignore TEMP

---

## 7. Đánh giá tổng thể

Giải pháp **Symlink Workspace Overlay**:

* Giải quyết triệt để giới hạn workspace sandbox của AntiGravity IDE
* Phù hợp kiến trúc multi-agent / leader–client
* Ổn định, mở rộng tốt, không phụ thuộc undocumented behavior

Đây là giải pháp **production-grade**, không phải workaround tạm thời.

---

## 8. Kết luận

Bài toán không nằm ở CLI hay số lượng cửa sổ IDE, mà nằm ở **workspace root isolation**. Việc tách PATH workspace nhưng trỏ về cùng source code bằng symlink là cách tiếp cận đúng đắn, sạch và bền vững nhất trong bối cảnh hiện tại của AntiGravity IDE.
