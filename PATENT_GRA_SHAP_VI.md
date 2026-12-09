# Có cần "GRA rankings" và "SHAP" cho hồ sơ sáng chế không?

Tài liệu này dành cho nhóm nghiên cứu đang chuẩn bị hồ sơ sáng chế (patent) từ dữ liệu bể phản ứng hai giai đoạn (giai đoạn 1 sinh H₂, giai đoạn 2 sinh CH₄). Nó trả lời một câu hỏi: hai phương pháp phân tích **GRA** (Grey Relational Analysis, phân tích quan hệ xám) và **SHAP** (giải thích mô hình học máy) có cần thiết cho sáng chế hay không, và nếu giữ lại thì nên đặt ở đâu.

> Lưu ý: đây là đánh giá về mặt kỹ thuật và dữ liệu, không phải tư vấn pháp lý. Nội dung cuối cùng của yêu cầu bảo hộ (claims) cần được luật sư/đại diện sở hữu công nghiệp xem xét.

## 1. Trả lời ngắn

**Không bắt buộc.** Sáng chế bảo hộ một **thiết bị** hoặc **phương pháp vận hành** (ví dụ: đặt cảm biến đo tải hữu cơ giữa hai bể, điều khiển pH/ORP trong một khoảng giá trị). GRA và SHAP chỉ là **công cụ phân tích** đã dùng để tìm ra ý tưởng; chúng không phải là đối tượng được bảo hộ và cũng không đủ làm bằng chứng cho hiệu quả của sáng chế.

Khuyến nghị:

| Phần của hồ sơ | GRA | SHAP | Nên dùng thay thế / bổ sung |
|---|---|---|---|
| Yêu cầu bảo hộ (claims) | Không đưa vào | Không đưa vào | Thiết bị, vị trí cảm biến, khoảng giá trị vận hành, quy tắc điều khiển |
| Bản mô tả: cách chọn biến | Có thể nhắc như bước sàng lọc ban đầu | Có thể nhắc như bước sàng lọc ban đầu | Liên hệ trong từng giai đoạn vận hành, kết quả soft sensor ([SENSOR_DESIGN.md](SENSOR_DESIGN.md)) |
| Bằng chứng hiệu quả (ví dụ thực hiện) | Không dùng | Không dùng | So sánh trước/sau khi thay đổi vận hành, và **một lần chạy xác nhận mới** |
| Phụ lục nội bộ / bài báo | Giữ được | Giữ được | — |

## 2. Một sáng chế cần chứng minh điều gì?

Một hồ sơ sáng chế thường phải đáp ứng:

1. **Tính mới**: giải pháp chưa được công bố.
2. **Trình độ sáng tạo**: không hiển nhiên đối với người trong ngành.
3. **Khả năng áp dụng công nghiệp**: làm lại được, cho kết quả lặp lại.
4. **Bộc lộ đầy đủ**: người trong ngành đọc bản mô tả là thực hiện được, và thấy được hiệu quả (thường qua ví dụ thực hiện có số liệu).

Những gì cần đưa ra vì vậy là: **cảm biến nào, đặt ở đâu, giữ biến nào trong khoảng nào, và kết quả tốt hơn bao nhiêu so với vận hành thông thường.** GRA và SHAP không trả lời trực tiếp các câu hỏi này.

## 3. Vì sao GRA không phù hợp làm bằng chứng

GRA xếp hạng mức độ "giống nhau về hình dạng" giữa chuỗi số liệu của một biến và chuỗi sản lượng. Trong dự án này nó có các hạn chế đã được kiểm tra (xem [README.md §4](README.md#4-gra-shap-and-variable-scatter-plots)):

- **Không cho biết chiều tác động.** GRA không phân biệt tăng hay giảm. Ở giai đoạn 2, Residual COD có liên hệ mạnh nhất với sản lượng CH₄ (r = −0,85) nhưng chỉ xếp thứ 4/6. Một sáng chế cần biết nên **tăng hay giảm** một biến, nên thứ hạng không có dấu là không đủ.
- **Không cho khoảng giá trị.** GRA chỉ cho thứ hạng, không cho "giữ ORP dưới bao nhiêu mV". Khoảng giá trị mới là nội dung có thể bảo hộ.
- **Thứ hạng phụ thuộc vào cách tiền xử lý.** Chỉ cần đổi cách chuẩn hóa (min–max + chia trung bình so với chỉ min–max):
  - Giai đoạn 1 / UseFeature: độ đồng thuận xếp hạng chỉ **0,14**. "Sugar" đứng thứ 1 ở cách này nhưng thứ 7 ở cách kia.
  - Giai đoạn 2 / Feature: tất cả điểm GRA nằm trong khoảng 0,961–0,990 (chênh lệch **0,029**). Thứ tự được quyết định bởi vài phần nghìn.

  Một kết luận đổi khi đổi cách tính sẽ dễ bị phản bác khi thẩm định.
- **Một số biến đứng đầu chỉ vì nằm trong công thức tính sản lượng.** Hàm lượng H₂ đứng thứ 1 ở giai đoạn 1, nhưng sản lượng H₂ = lưu lượng khí × % H₂. Đây là quan hệ toán học, không phải phát hiện về quá trình.
- **Lẫn với xu hướng theo thời gian.** Trong 81 ngày, tỷ lệ rỉ đường (molasses) tăng dần 0 → 20 → 40 → 60 %, và nhiều biến cùng tăng theo. GRA trên toàn bộ chuỗi không tách được "biến này tốt" khỏi "cả hai cùng tăng theo thời gian". Phân tích trong [SENSOR_DESIGN.md](SENSOR_DESIGN.md) cho thấy một số "khoảng tốt" trên toàn chuỗi (COD removal giai đoạn 2, outlet COD, pH) **biến mất khi xét trong từng giai đoạn vận hành**.

## 4. Vì sao SHAP không phù hợp làm bằng chứng

SHAP cho biết **mô hình học máy** đã dựa vào biến nào để dự đoán. Nó giải thích mô hình, **không giải thích quá trình sinh học**:

- **Mô hình chưa được kiểm chứng đủ tốt.**
  - Ở bước feature groups, mô hình Random Forest được huấn luyện trên một lần chia ngẫu nhiên 80/20, và bộ kiểm tra được dùng lại nhiều lần.
  - Ở bước dự báo chuỗi thời gian, mô hình được SHAP giải thích (+ Both) **thua cách dự báo đơn giản "ngày mai bằng hôm nay"** (persistence) khi kiểm chứng theo thời gian.

  Giải thích một mô hình kém không cho bằng chứng về cách vận hành tốt.
- **"Mô hình dựa vào X" không có nghĩa là "thay đổi X sẽ thay đổi sản lượng".** Ví dụ: mô hình Selected S1+S2 dựa nhiều vào Outlet sugar giai đoạn 1. Nhưng trong giai đoạn kiểm tra, quan hệ này đảo chiều (từ +0,06 thành −0,20 đến −0,28 L/L/d), làm dự báo sai.
- **Kết quả phụ thuộc vào loại mô hình.** Đổi Random Forest sang mô hình khác thì thứ tự SHAP có thể khác. Sáng chế không nên dựa vào lựa chọn mô hình.
- Với mô hình Ridge, SHAP chỉ là hệ số × (giá trị − trung bình). Nó cho biết ngày kiểm tra **khác bao xa** so với dữ liệu huấn luyện, chứ không cho biết giá trị nên đặt.

## 5. Điều gì thực sự hỗ trợ hồ sơ sáng chế

Các phân tích trong [SENSOR_DESIGN.md](SENSOR_DESIGN.md) gần với yêu cầu của sáng chế hơn:

| Câu hỏi của sáng chế | Phân tích đã có | Kết quả hiện tại |
|---|---|---|
| Cần đặt cảm biến mới ở đâu? | **A. Soft sensor**: thử ước lượng 6 chỉ tiêu COD/đường từ các cảm biến online | Không mô hình nào tốt hơn việc dùng lại kết quả phòng thí nghiệm gần nhất. Vì vậy cần **đo trực tiếp tải hữu cơ giữa hai bể** (liên hệ giữa hai giai đoạn r = +0,83). |
| Giữ biến nào, theo chiều nào? | **B. Liên hệ trong từng giai đoạn vận hành** (đã loại xu hướng thời gian, có khoảng tin cậy bootstrap) | Giai đoạn 1: ORP âm hơn đi cùng H₂ cao hơn (ρ = −0,41); nước vào giàu đường/COD hơn đi cùng H₂ cao hơn (ρ = +0,39 / +0,28). Giai đoạn 2: ORP âm hơn đi cùng CH₄ cao hơn nhưng yếu (ρ = −0,24). |
| Điều kiện vận hành nào tốt nhất? | **C. So sánh trước/sau mỗi thay đổi vận hành** | H₂ cao nhất ở 60 % rỉ đường, pH ≈ 6 (8,6 L/L/d). Có dấu hiệu đánh đổi: CH₄ cao nhất đúng lúc H₂ giảm mạnh. |

Tất cả kết quả trên vẫn chỉ là **giả thuyết** vì chỉ có một lần chạy. Bằng chứng mạnh nhất cho sáng chế sẽ là **một lần chạy xác nhận** theo các giả thuyết H1–H6 trong [SENSOR_DESIGN.md](SENSOR_DESIGN.md), ví dụ:

- lắp cảm biến tải hữu cơ online giữa hai bể và so sánh với vận hành thông thường;
- xen kẽ các khối pH 6,0 và 5,5 mà không thay đổi thiết bị.

Trước khi chạy, cần:

- **ghi lại giả thuyết và cách phân tích trước khi có dữ liệu**, để việc xác nhận không bị ảnh hưởng bởi kết quả;
- **ghi thể tích làm việc của cả hai bể**, để tính được năng lượng tổng (H₂ + CH₄) và chứng minh lợi ích thực.

## 6. Nếu vẫn muốn giữ GRA và SHAP

Có thể giữ, với vai trò phụ:

- Trong bản mô tả, viết một câu như: *"Các biến ứng viên được sàng lọc ban đầu bằng phân tích quan hệ xám và giải thích mô hình (SHAP), sau đó được kiểm tra lại bằng phân tích trong từng giai đoạn vận hành và thí nghiệm xác nhận."* Bằng chứng chính vẫn là phần kiểm tra lại và thí nghiệm xác nhận.
- **Không** viết claim dạng "phương pháp chọn cảm biến bằng GRA". GRA và SHAP là phương pháp đã công bố rộng rãi; dùng chúng cho một bộ dữ liệu mới khó được xem là có trình độ sáng tạo, và một phương pháp phân tích dữ liệu thuần túy có thể bị xếp vào nhóm không được bảo hộ ở nhiều quốc gia.
- Khi trích dẫn thứ hạng GRA, luôn kèm dấu tương quan (r) và kết quả kiểm tra độ nhạy (`gra_sensitivity.csv`), để người đọc không hiểu nhầm thứ hạng là chiều tác động.
- GRA và SHAP vẫn hữu ích cho **bài báo khoa học** hoặc báo cáo nội bộ, nơi mục tiêu là mô tả dữ liệu chứ không phải chứng minh hiệu quả.

## 7. Tóm tắt

- GRA và SHAP: **không cần** cho claims, **không đủ** làm bằng chứng. Có thể nhắc đến như bước sàng lọc ban đầu.
- Nội dung cần cho sáng chế: vị trí cảm biến, chiều và khoảng giá trị của biến vận hành, và hiệu quả đo được so với vận hành thông thường.
- Bước tiếp theo quan trọng nhất: **thiết kế và thực hiện lần chạy xác nhận** dựa trên H1–H6.

## Tài liệu liên quan

- [SENSOR_DESIGN.md](SENSOR_DESIGN.md): phân tích cảm biến, khoảng giá trị tốt và tác động của thay đổi vận hành (tiếng Anh).
- [FEATURE_GROUP_RESULTS.md](FEATURE_GROUP_RESULTS.md): kết quả GRA, SHAP và so sánh 5 mô hình (tiếng Anh).
- [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md): dự báo CH₄ ngày hôm sau và SHAP của mô hình chuỗi thời gian (tiếng Anh).
- [README.md](README.md): cách chạy và chi tiết phương pháp GRA/SHAP.
