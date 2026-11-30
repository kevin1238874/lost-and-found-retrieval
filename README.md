# Tìm đồ thất lạc bằng mô tả tiếng Việt

Bài lab môn CS336 – Truy vấn thông tin, Trường Đại học Công nghệ Thông tin (UIT).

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

## Quy trình đánh giá

1. Viết **10 truy vấn tự nhiên bằng tiếng Việt** theo những gì chủ đồ có thể nhớ, chẳng hạn màu sắc, quai, khóa, họa tiết hoặc chữ trên món đồ. Ví dụ *“bình nước xanh dương trong suốt có vạch chia”*.
2. Với từng truy vấn, **xem toàn bộ 50 ảnh**, ghi **tất cả ID phù hợp** và chốt đáp án **trước khi chạy** hai phương pháp.
3. Chạy cả hai phương pháp trên cùng 10 truy vấn và lưu **top 5 theo đúng thứ hạng** của từng phương pháp cho từng câu.
4. Tính **Hit@5** riêng cho mỗi phương pháp bằng `(số câu có ít nhất một ID đúng trong top 5) / 10`.
5. Chọn **một trường hợp xử lý chưa tốt**. Đối chiếu các ảnh trả về với đáp án và giải thích dựa trên kết quả thực tế.

## Kịch bản demo 5 phút

| Thời lượng | Nội dung |
| --- | --- |
| 1 phút | Chạy một câu cho kết quả tốt và chỉ ra ảnh đúng trong hai hàng kết quả. |
| 2 phút | Chạy một câu còn hạn chế và đối chiếu ảnh trả về với đáp án. |
| 2 phút | Sửa trực tiếp một câu tại lớp, chạy lại và quan sát thứ hạng thay đổi. |

Truy vấn sửa tại lớp nằm **ngoài 10 câu dùng để tính Hit@5**.

## Trạng thái hiện tại

- Đã khởi tạo repo Git trên nhánh `main`, xác minh bộ dữ liệu 50 ảnh bản 2 và hoàn thành README.
- Phần tìm kiếm chưa được triển khai ở bước khởi tạo. Lệnh chạy mô hình, lệnh mở demo và số đo Hit@5 sẽ được bổ sung sau khi chạy thực tế.
- Bước tiếp theo của nhóm là chốt 10 truy vấn và danh sách ID đúng cho từng câu trước khi chạy hai phương pháp.
