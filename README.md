# LAB 19 · Water-Jug Synthetic Dataset

**Thành viên duy nhất:** Lê Hoàng Anh (`2A202603691`) · Lớp `L3A`

Project dựng environment đong nước có thể chấm tự động. Policy tổng hợp tạo trajectory; verifier phát PASS/FAIL và lý do; generator tách mẫu đạt và bị loại. Không gọi LLM/API: đây là synthetic-policy output, không phải dữ liệu model.

## Chạy lại

Yêu cầu Python 3.10+; không cần cài package:

```powershell
python -m unittest discover -s tests -v
python -m synthetic_dataset_lab.generate --tasks 12 --attempts 8 --seed 19 --output data
```

Lệnh thứ hai ghi đè ba file dataset trong `data/`. Cùng tham số sẽ tạo cùng kết quả.

## Environment và verifier

Task có hai bình A/B; sáu action để đổ đầy, đổ hết hoặc rót nước. `reset(seed)` tái tạo task, `step(action)` cập nhật state. BFS tìm lời giải và chỉ tạo task có lời giải. `verify_trajectory(task, actions)` replay từ đầu, kiểm tra action hợp lệ, tối đa 40 bước, và PASS khi một bình đạt đúng mục tiêu. State cuối do candidate tự khai báo không được tin cậy.

### Thử lừa verifier

Ca thử: nối thêm `fill_A` sau lời giải đúng. Verifier từ chối với `FAIL / actions_after_goal`, không chấp nhận trajectory chỉ vì đã từng đạt mục tiêu giữa chừng. Có test tự động.

## Dataset và số liệu

`data/accepted.jsonl` có mẫu PASS; `data/rejected.jsonl` lưu FAIL cùng lý do; `data/summary.json` ghi cấu hình và số liệu. Mỗi record có task, prompt, policy, actions và kết quả để chấm lại.

Lần chạy chuẩn (12 task × 8 attempts, seed 19): **96 candidates, 37 giữ, 59 loại** (51 `goal_not_reached`, 8 `actions_after_goal`), pass rate **0.3854**. Các policy `reference_solver`, `truncated_solution`, `noisy_solver`, `post_goal_spam`, `empty_response` là baseline tổng hợp, không đại diện năng lực/pass rate của LLM.

## Giới hạn

- Task chỉ là puzzle đong nước; policy được tổng hợp theo seed, không sampling từ LLM.
- Verifier không đánh giá giải thích hoặc tính tối ưu; các task đều có lời giải BFS dài 2–12 bước, không bao phủ task vô nghiệm.

## Thành viên và đóng góp

**Lê Hoàng Anh (`2A202603691`)** thực hiện toàn bộ code, dataset, tests và tài liệu. Có dùng AI coding assistant hỗ trợ triển khai; số liệu được tái tạo và kiểm tra bằng các lệnh trên.

## Tài liệu lab

- [Thông tin nhóm và phân công](TEAM.md)
- [Rubric](RUBRIC.md)
- [Guide tương tác offline](guide/index.html)
