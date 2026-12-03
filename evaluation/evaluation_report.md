# Báo cáo đánh giá truy vấn ảnh đồ thất lạc

## Kết quả trên 10 truy vấn

Hit@5 là tỷ lệ câu có ít nhất một ảnh đúng trong 5 kết quả đầu. Các số đo dưới đây lấy từ lần chạy trên CPU bằng Windows và Python 3.11 trong môi trường Conda `.conda`. Ma trận vectơ ảnh SigLIP 2 được tính trước có kích thước `(50, 768)`, tương ứng 50 ảnh, mỗi ảnh có 768 chiều. [Kết quả đánh giá chi tiết](results_top5.json)

| Phương pháp | Số câu đúng | Hit@5 | NDCG@5 | Thời gian trung bình (ms/câu) |
| --- | ---: | ---: | ---: | ---: |
| TF-IDF (`caption_vi`) | 10/10 | 100% | 0.9463 | 1.69 |
| SigLIP 2 (`google/siglip2-base-patch16-224`, CPU) | 10/10 | 100% | 1.0000 | 71.79 |

NDCG@5 dùng độ liên quan nhị phân, lấy trung bình trên 10 truy vấn. Các số đo được ghi nhận khi chạy lại cả hai phương pháp trên CPU.

## Thứ hạng của từng truy vấn

Mỗi ô top 5 liệt kê ảnh từ hạng 1 đến hạng 5. Dấu ✓ đánh dấu ảnh khớp đáp án.

| Mã | Truy vấn | Đáp án | Top 5 TF-IDF | Top 5 SigLIP 2 |
| --- | --- | --- | --- | --- |
| Q01 | bình nước xanh dương trong suốt có vạch chia | `I003` | `I003` ✓, `I007`, `I027`, `I001`, `I006` | `I003` ✓, `I001`, `I002`, `I007`, `I006` |
| Q02 | bình nước nhựa trong suốt có ống hút bên trong | `I007`, `I008` | `I007` ✓, `I027`, `I039`, `I006`, `I008` ✓ | `I007` ✓, `I008` ✓, `I003`, `I006`, `I001` |
| Q03 | balo kẻ ô vuông màu đỏ xám đen | `I018` | `I018` ✓, `I020`, `I011`, `I015`, `I017` | `I018` ✓, `I020`, `I016`, `I013`, `I014` |
| Q04 | cặp màu xanh lá phối đen có hai dây đai khóa cài ngang mặt trước | `I016` | `I016` ✓, `I011`, `I013`, `I028`, `I023` | `I016` ✓, `I019`, `I013`, `I020`, `I011` |
| Q05 | túi đựng bút bằng nhựa trong suốt có khóa kéo màu xanh dương | `I027` | `I027` ✓, `I015`, `I039`, `I026`, `I007` | `I027` ✓, `I021`, `I023`, `I022`, `I028` |
| Q06 | bóp viết màu xanh đậm phối cam có chữ STAR màu đỏ ở giữa | `I028` | `I028` ✓, `I017`, `I021`, `I033`, `I037` | `I028` ✓, `I021`, `I030`, `I022`, `I023` |
| Q07 | ô màu đỏ có tay cầm móc cong | `I031`, `I032` | `I032` ✓, `I039`, `I034`, `I020`, `I036` | `I031` ✓, `I032` ✓, `I033`, `I034`, `I037` |
| Q08 | dù nền trắng có chấm bi nhỏ nhiều màu | `I034` | `I034` ✓, `I025`, `I002`, `I021`, `I014` | `I034` ✓, `I038`, `I040`, `I033`, `I031` |
| Q09 | sổ tay bìa đen có dây thun và miếng lego màu đỏ gắn ở góc | `I044` | `I044` ✓, `I048`, `I041`, `I046`, `I042` | `I044` ✓, `I042`, `I041`, `I048`, `I047` |
| Q10 | cuốn sổ bìa màu đỏ có dây thun buộc dọc | `I041`, `I046` | `I041` ✓, `I046` ✓, `I042`, `I045`, `I048` | `I041` ✓, `I046` ✓, `I050`, `I042`, `I045` |

## Phân tích trường hợp xử lý chưa tốt (`Q07`)

Truy vấn **“ô màu đỏ có tay cầm móc cong”** có hai đáp án `I031` và `I032`. TF-IDF xếp `I032` hạng 1 (0.3614) nên vẫn đạt Hit@5 cho câu này. Tuy nhiên, khi xét đủ 50 ảnh, `I031` chỉ đứng hạng 16/50 (0.0394), còn balo đỏ `I020` lọt vào hạng 4 (0.1323). Truy vấn dùng từ “ô”, trong khi `caption_vi` của `I031` dùng “dù” và mô tả “cán dài màu nâu” mà thiếu “tay cầm” và “cong”. Sự khác biệt từ vựng làm giảm mức khớp của ảnh đúng, trong khi đặc điểm “đỏ” cũng xuất hiện ở mô tả balo.

SigLIP 2 xếp `I031` hạng 1 (0.1334) và `I032` hạng 2 (0.1244), với cả 5 ảnh trả về đều thuộc nhóm Dù. Trên toàn bộ 10 truy vấn, 50/50 vị trí top 5 của SigLIP 2 chứa ảnh đúng nhóm đồ, và cả hai đáp án đều đứng ở hạng 1–2 trong cả ba câu đa đáp án (`Q02`, `Q07`, `Q10`). TF-IDF trả ít nhất một ảnh khác nhóm trong 7/10 câu (`Q01`, `Q02`, `Q04`, `Q05`, `Q06`, `Q07`, `Q08`). Ở `Q02`, đáp án `I008` đứng hạng 5 sau hộp bút `I027` (hạng 2) và dù `I039` (hạng 3). [Kết quả đánh giá chi tiết](results_top5.json)

Có thể thử chuẩn hóa từ đồng nghĩa theo ngữ cảnh, chẳng hạn “ô” và “dù” khi chỉ vật che mưa, hoặc kết hợp thứ hạng TF-IDF và SigLIP 2 trong tìm kiếm lai.

## Kịch bản demo 5 phút

1. **1 phút · Câu làm tốt (`Q09`).** Chạy “sổ tay bìa đen có dây thun và miếng lego màu đỏ gắn ở góc”. Chỉ ra ảnh `I044` đứng hạng 1 ở cả hai hàng.
2. **2 phút · Câu còn hạn chế (`Q07`).** Chạy “ô màu đỏ có tay cầm móc cong”. Đối chiếu `I031` và `I032` ở hai hạng đầu của SigLIP 2 với hàng TF-IDF, nơi `I032` đứng hạng 1 và balo `I020` đứng hạng 4.
3. **2 phút · Sửa trực tiếp tại lớp.** Chạy “ô trong suốt có cán cong”, rồi sửa thành “dù nhựa trong suốt có tay cầm cong màu trắng” để quan sát thứ hạng của `I039`. Cả hai phiên bản của câu này nằm **ngoài 10 câu tính Hit@5**. Thứ hạng quan sát được trong lần chạy thử được ghi bên dưới.

| Lần chạy | TF-IDF | SigLIP 2 |
| --- | --- | --- |
| Trước khi sửa | Hạng 1 `I007` (Bình nước, 0.2464), hạng 2 `I039` (Dù, 0.2120), hạng 3 `I027` (Hộp bút, 0.1634), hạng 4 `I006` (Bình nước, 0.1510), hạng 5 `I040` (Dù, 0.1385). | Hạng 1 `I040` (0.1103), hạng 2 `I035`, hạng 3 `I031`, hạng 4 `I034`, hạng 5 `I038`. Cả 5 ảnh đều thuộc nhóm Dù. |
| Sau khi sửa | `I039` lên hạng 1 (0.5252). | `I039` vào hạng 3 (0.0818), sau `I040` hạng 1 (0.1124) và `I038` hạng 2 (0.0833). |
