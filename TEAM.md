# Team

LAB 19 · Dataset từ environment của bạn.

## Thông tin nhóm

- **Tên nhóm:** `LeHoangAnh`
- **Lớp:** `L3A`
- **Nơi nộp:** repository này
- **Task:** giải puzzle đong nước bằng hai bình; sinh trajectory và lọc bằng verifier chạy lại các action

## Thành viên

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
| 1 | Lê Hoàng Anh | 2A202603691 | Environment, verifier, sinh/lọc dataset, README và kiểm thử |

## Cá nhân

## LeHoangAnh-2A202603691

### Phần việc phụ trách

Toàn bộ project: `synthetic_dataset_lab/environment.py`, `synthetic_dataset_lab/verifier.py`, `synthetic_dataset_lab/generate.py`, `tests/test_synthetic_dataset_lab.py` và `data/`.

### Đóng góp cụ thể

Environment có `reset(seed)`, sáu action và state của hai bình. BFS xác nhận task giải được và cung cấp đáp án tham chiếu. Verifier replay action, giới hạn 40 bước, chỉ PASS khi đạt đúng mục tiêu, đồng thời trả lý do FAIL. Đã thử ca lách nối thêm action sau khi đạt mục tiêu; verifier từ chối với `actions_after_goal`.

Generator tạo trajectory bằng các policy tổng hợp có tên rõ ràng, không gọi model. Dataset tách mẫu PASS và FAIL; mỗi mẫu FAIL giữ nguyên nguyên nhân để kiểm tra lại.

### Bằng chứng

Chạy `python -m unittest discover -s tests -v` để chạy kiểm thử và `python -m synthetic_dataset_lab.generate --tasks 12 --attempts 8 --seed 19 --output data` để tái tạo 96 lượt. AI coding assistant được dùng hỗ trợ viết code; kết quả được xác minh bằng tests và lệnh tái tạo.
