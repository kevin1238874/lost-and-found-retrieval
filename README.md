# Tìm đồ thất lạc bằng mô tả tiếng Việt

Bài thực hành môn CS336.R12 – Truy vấn thông tin đa phương tiện, Trường Đại học Công nghệ Thông tin (UIT).

## Thành viên nhóm

| STT | Họ và tên | MSSV |
| --- | --- | --- |
| 1 | Nguyễn Minh Phú | 23521184 |
| 2 | Nguyễn Tuấn Kiệt | 24520016 |

## Tổng quan hệ thống

Người dùng nhập một câu mô tả bằng tiếng Việt. Hệ thống trả về **hai hàng kết quả**, mỗi hàng hiển thị **5 ảnh** có thứ hạng cao nhất của một phương pháp.

- **TF-IDF** so sánh câu truy vấn với mô tả tiếng Việt trong cột `caption_vi` của `metadata.csv`.
- **SigLIP 2** (`google/siglip2-base-patch16-224`) so sánh trực tiếp cùng câu truy vấn tiếng Việt với ảnh. Với bộ dữ liệu này, hệ thống tính trước 50 vectơ đặc trưng ảnh, sau đó xếp hạng trên CPU theo độ tương đồng cosine giữa vectơ truy vấn và các vectơ ảnh.

[Kho mã nguồn tham khảo của môn học](https://github.com/Hungquan5/retrievalBaseline)

## Bộ dữ liệu

Thư mục `data/CS336_Do_that_lac_50_anh/` chứa 50 ảnh đồ thất lạc có ID từ `I001` đến `I050`.

| Nhóm | Dải ID | Số ảnh |
| --- | --- | ---: |
| Bình nước | `I001`–`I010` | 10 |
| Balo | `I011`–`I020` | 10 |
| Hộp bút | `I021`–`I030` | 10 |
| Dù | `I031`–`I040` | 10 |
| Sổ tay | `I041`–`I050` | 10 |

Hai ảnh nhận diện bộ dữ liệu bản 2 là `I034`, dù nền sáng có chấm bi nhiều màu, và `I044`, sổ tay bìa đen có dây thun và miếng LEGO đỏ.

- `images/` chứa 50 ảnh JPG.
- `metadata.csv` dùng UTF-8 có BOM và chứa mô tả, kích thước, nguồn, tác giả, thông tin ghi công và giấy phép của từng ảnh. Cột `image_path` lưu đường dẫn tính từ thư mục chứa CSV.
- `xem_anh.html` là trình xem ảnh ngoại tuyến kèm tùy chọn hiện mô tả tiếng Việt.
- README đi kèm bộ dữ liệu và thông tin nguồn, tác giả, giấy phép được giữ nguyên. [README nguồn của bộ dữ liệu](data/CS336_Do_that_lac_50_anh/README.md)

## Cách xem dữ liệu ngay trên Windows

Từ thư mục gốc của repo, chạy lệnh sau trong PowerShell hoặc nhấp đúp vào `xem_anh.html` trong File Explorer.

```powershell
Start-Process .\data\CS336_Do_that_lac_50_anh\xem_anh.html
```

Bỏ chọn **Hiện mô tả tiếng Việt** khi tự xem ảnh để đặt truy vấn và lập đáp án.

Trong PowerShell, dùng `Import-Csv` với mã hóa UTF-8 để đếm bản ghi và xem tên các cột.

```powershell
$rows = @(Import-Csv -LiteralPath .\data\CS336_Do_that_lac_50_anh\metadata.csv -Encoding UTF8)
$columns = @($rows[0].PSObject.Properties.Name)
$rows.Count
$columns.Count
$columns -join ', '
```

Khi lệnh `python` trỏ đến Python 3 trên Windows, chạy đoạn sau trong PowerShell. Mã hóa `utf-8-sig` tự bỏ BOM ở đầu tệp khi đọc.

```powershell
@'
import csv
from pathlib import Path

path = Path("data/CS336_Do_that_lac_50_anh/metadata.csv")
with path.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    columns = reader.fieldnames
    row_count = sum(1 for _ in reader)

print(row_count)
print(len(columns))
print(", ".join(columns))
'@ | python -
```

Cả hai cách đều cho 50 bản ghi dữ liệu và 14 cột. Dòng tiêu đề được tính riêng.

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
| --- | --- |
| `app.py` | Giao diện tìm kiếm Streamlit. |
| `requirements.txt` | Các thư viện Python cần cài. |
| `src/` | Đọc dữ liệu, truy vấn TF-IDF, SigLIP 2 và độ đo NDCG@5. |
| `scripts/` | Tính trước vectơ ảnh và chạy đánh giá. |
| `evaluation/` | Truy vấn, đáp án, kết quả và báo cáo đánh giá. |
| `artifacts/` | Ma trận vectơ ảnh SigLIP 2 đã tính trước. |
| `data/` | Bộ dữ liệu ảnh và thông tin nguồn. |

## Cài đặt và chạy trên Windows (PowerShell)

Yêu cầu **Python 3.11** trên Windows. Lần đánh giá mới nhất trong repo chạy bằng Python 3.11 trên CPU (Conda `.conda`); hướng dẫn dưới đây dùng `.venv` tiêu chuẩn và cho cùng kết quả thứ hạng.

1. Tải mã nguồn về máy (nếu chưa có) và mở PowerShell tại thư mục gốc của repo.

   ```powershell
   git clone https://github.com/kevin1238874/lost-and-found-retrieval.git
   cd lost-and-found-retrieval
   ```

2. Tạo môi trường ảo `.venv`, cài PyTorch bản CPU trước rồi cài các thư viện trong `requirements.txt`.

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
   python -m pip install -r requirements.txt
   ```

   - Nếu máy không có lệnh `py`, thay dòng đầu bằng `python -m venv .venv`.
   - Nếu PowerShell chặn chạy `Activate.ps1` (lỗi *ExecutionPolicy*), chạy `Set-ExecutionPolicy -Scope Process Bypass` rồi kích hoạt lại, hoặc gọi trực tiếp `.\.venv\Scripts\python.exe` và `.\.venv\Scripts\streamlit.exe`.

3. Mở giao diện tìm kiếm gồm hai hàng, mỗi hàng 5 ảnh. File vectơ ảnh `artifacts/siglip2_image_embeddings.npz` đã có sẵn trong repo nên không cần tính trước lại.

   ```powershell
   streamlit run app.py
   ```

   Lần đầu chạy `streamlit run app.py` hoặc `python scripts/evaluate.py`, máy cần kết nối Internet để tải trọng số `google/siglip2-base-patch16-224` từ Hugging Face. Nếu gặp lỗi mạng CDN trên Windows, đặt biến môi trường sau trong cùng cửa sổ PowerShell rồi chạy lại:

   ```powershell
   $env:HF_HUB_DISABLE_XET = "1"
   ```

4. *(Tùy chọn)* Chạy lại đánh giá hoặc tạo lại dữ liệu dẫn xuất:

   ```powershell
   # Chạy lại cả hai phương pháp trên 10 truy vấn và cập nhật evaluation/results_top5.json
   python scripts/evaluate.py

   # Tính lại NDCG@5 trực tiếp từ results_top5.json mà không cần nạp lại SigLIP 2
   python scripts/evaluate.py --from-results

   # Chỉ cần chạy khi muốn tạo lại ma trận (50, 768) vectơ ảnh từ đầu
   python scripts/precompute_siglip2.py --force
   ```

## Quy trình đánh giá

1. Viết **10 truy vấn tự nhiên bằng tiếng Việt** theo những gì chủ đồ có thể nhớ, chẳng hạn màu sắc, quai, khóa, họa tiết hoặc chữ trên món đồ. Ví dụ *“bình nước xanh dương trong suốt có vạch chia”*.
2. Với từng truy vấn, **xem toàn bộ 50 ảnh**, ghi **tất cả ID phù hợp** và chốt đáp án **trước khi chạy** hai phương pháp.
3. Chạy cả hai phương pháp trên cùng 10 truy vấn và lưu **top 5 theo đúng thứ hạng** của từng phương pháp cho từng câu.
4. Tính **Hit@5** riêng cho mỗi phương pháp bằng `(số câu có ít nhất một ID đúng trong top 5) / 10`. Tính **NDCG@5** cho từng truy vấn bằng DCG@5 / IDCG@5, với độ liên quan nhị phân (ảnh thuộc đáp án là 1, ảnh khác là 0), trọng số ở hạng `i` là `1 / log2(i + 1)`. IDCG dùng tối đa 5 ảnh đúng; kết quả chung là trung bình trên 10 truy vấn.
5. Chọn **một trường hợp xử lý chưa tốt**. Đối chiếu các ảnh trả về với đáp án và giải thích dựa trên kết quả thực tế.

## Kết quả đánh giá thực tế

| Phương pháp | Số câu đúng | Hit@5 | NDCG@5 | Thời gian trung bình (ms/câu) |
| --- | ---: | ---: | ---: | ---: |
| TF-IDF (`caption_vi`) | 10/10 | 100% | 0.9463 | 1.69 |
| SigLIP 2 (`google/siglip2-base-patch16-224`, CPU) | 10/10 | 100% | 1.0000 | 71.79 |

NDCG@5 và thời gian được đo khi chạy lại cả hai phương pháp trong môi trường Conda `.conda` trên CPU. TF-IDF đạt Hit@5 cho mọi câu nhưng NDCG@5 thấp hơn vì một số đáp án ở vị trí thấp hoặc không nằm trong top 5. Có thể tính lại từ kết quả đã lưu bằng `python scripts/evaluate.py --from-results`.

Ở `Q07` (*“ô màu đỏ có tay cầm móc cong”*), TF-IDF xếp đáp án `I032` hạng 1, đáp án `I031` hạng 16/50 và balo đỏ `I020` hạng 4. Truy vấn dùng “ô”, còn mô tả của `I031` dùng “dù” và thiếu “tay cầm”, “cong”. SigLIP 2 xếp được cả `I031` và `I032` ở hạng 1–2, với cả 5 ảnh đều thuộc nhóm Dù. [Báo cáo và phân tích](evaluation/evaluation_report.md) · [Kết quả top 5 dạng JSON](evaluation/results_top5.json)

## Trạng thái hiện tại

- Đã triển khai TF-IDF và SigLIP 2 trên CPU cho bộ dữ liệu 50 ảnh bản 2.
- Đã tính trước 50 vectơ ảnh và lưu kết quả đánh giá thực tế trên 10 truy vấn đã chốt cùng đáp án.
- Đã triển khai giao diện Streamlit với hai hàng kết quả.
