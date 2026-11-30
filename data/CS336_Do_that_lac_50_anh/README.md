# Tìm đồ thất lạc bằng mô tả tiếng Việt – tập 50 ảnh cho CS336 (bản 2)

Bộ ảnh mô phỏng nhu cầu sinh viên tìm lại đồ cá nhân qua đặc điểm nhìn thấy. Ảnh được sưu tầm từ Wikimedia Commons và minh họa tình huống tìm đồ tại trường. Địa điểm, người chụp và bối cảnh thực tế của từng ảnh được ghi ở trang nguồn.

## Xem dữ liệu

Giải nén toàn bộ ZIP rồi mở **xem_anh.html** bằng trình duyệt. Chọn ảnh để xem lớn. Bỏ chọn “Hiện mô tả tiếng Việt” khi tự đặt truy vấn và ghi ID phù hợp theo nội dung ảnh. Trang xem ảnh mở được ngoại tuyến. Các liên kết nguồn cần kết nối Internet.

| Nhóm | Dải ID | Số ảnh |
|---|---|---:|
| Bình nước | I001–I010 | 10 |
| Balo | I011–I020 | 10 |
| Hộp bút | I021–I030 | 10 |
| Dù | I031–I040 | 10 |
| Sổ tay | I041–I050 | 10 |

## Tệp dùng cho hai phương pháp

- **images/** chứa 50 tệp JPEG riêng. Mỗi tên tệp là một ID cố định.
- **metadata.csv** dùng UTF-8 có BOM. Hai cột chính cho truy vấn là **image_path** (đường dẫn tương đối từ thư mục này) và **caption_vi** (mô tả bằng tiếng Việt). TF-IDF có thể đọc cột caption_vi, còn bộ mã hóa ảnh đọc image_path.
- Các cột **source_title**, **source_page**, **original_image_url**, **author**, **attribution**, **license**, **license_url** và **changes_vi** ghi nguồn và thông tin ghi công theo từng ID. Khi phân phối lại ảnh, giữ thông tin ghi công và giấy phép tương ứng của ảnh đó.
- Mô tả tập trung vào màu sắc, chất liệu, hình dáng, kiểu khóa, quai, họa tiết và chữ nhìn thấy trên món đồ. Khi lập đáp án cho một truy vấn, hãy đối chiếu với ảnh của cả 50 ID.

## Thay đổi ở bản 2

| ID | Nội dung cập nhật |
|---|---|
| I032, I033 | Cắt gần hai chiếc dù. |
| I034 | Thay bằng dù nền sáng có chấm bi nhiều màu. |
| I043 | Cắt gần sổ bìa nâu có số 2017. |
| I044 | Thay bằng sổ bìa đen có dây thun và miếng LEGO đỏ. |
| I045 | Cắt riêng cuốn sổ bìa xanh dương từ ảnh có hai cuốn sổ. |

Các ID và đường dẫn tương đối giữ nguyên. Nếu đã trích xuất vector ảnh hoặc lập chỉ mục TF-IDF từ bản cũ, hãy tạo lại từ thư mục này trước khi so sánh.
