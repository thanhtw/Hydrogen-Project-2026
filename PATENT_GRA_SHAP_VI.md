# Có cần "GRA rankings" và "SHAP" cho hồ sơ sáng chế không?

Tài liệu này dành cho nhóm nghiên cứu đang chuẩn bị hồ sơ sáng chế (patent) từ dữ liệu bể phản ứng hai giai đoạn (giai đoạn 1 sinh H₂, giai đoạn 2 sinh CH₄). Nó trả lời một câu hỏi: hai phương pháp phân tích **GRA** (Grey Relational Analysis, phân tích quan hệ xám) và **SHAP** (giải thích mô hình học máy) có cần thiết cho sáng chế hay không, và nếu giữ lại thì nên đặt ở đâu.

> Lưu ý: đây là đánh giá về mặt kỹ thuật và dữ liệu, không phải tư vấn pháp lý. Nội dung cuối cùng của yêu cầu bảo hộ (claims) cần được luật sư/đại diện sở hữu công nghiệp xem xét.

## 1. Trả lời ngắn

**Không bắt buộc cho phần yêu cầu bảo hộ, nhưng hữu ích để quyết định cảm biến nào cần tích hợp trước.** GRA và SHAP hiện được dùng trong phần D của [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md) để xếp hạng mức độ quan trọng của từng biến và lập thứ tự ưu tiên cảm biến (xem [mục 6](#6-gra-và-shap-đã-được-dùng-để-ưu-tiên-cảm-biến-phần-d)).

Sáng chế bảo hộ một **thiết bị** hoặc **phương pháp vận hành** (ví dụ: đặt cảm biến đo tải hữu cơ giữa hai bể, điều khiển pH/ORP trong một khoảng giá trị). GRA và SHAP chỉ là **công cụ phân tích** đã dùng để tìm ra ý tưởng; chúng không phải là đối tượng được bảo hộ và cũng không đủ làm bằng chứng cho hiệu quả của sáng chế.

Khuyến nghị:

| Phần của hồ sơ | GRA | SHAP | Nên dùng thay thế / bổ sung |
|---|---|---|---|
| Yêu cầu bảo hộ (claims) | Không đưa vào | Không đưa vào | Thiết bị, vị trí cảm biến, khoảng giá trị vận hành, quy tắc điều khiển |
| Bản mô tả: cách chọn biến và thứ tự ưu tiên cảm biến | **Có**: xếp hạng mức độ quan trọng (đã căn chiều) | **Có**: xếp hạng mức độ quan trọng | Luôn đi kèm liên hệ trong từng giai đoạn vận hành và kết quả soft sensor ([SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md), phần A, B, D) |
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
| Cần đặt cảm biến mới ở đâu? | **A. Soft sensor**: thử ước lượng 6 chỉ tiêu COD/đường từ các cảm biến online | Không mô hình nào tốt hơn việc dùng lại kết quả phòng thí nghiệm gần nhất (pilot: cũng không với COD). Vì vậy cần **đo trực tiếp tải hữu cơ giữa hai bể**. Hiệu suất loại bỏ giai đoạn 2 được tính từ chính giá trị đầu ra giai đoạn 1, nên không có nó thì không biết được tải của giai đoạn 2. (Liên hệ "r = +0,83" từng nêu phần lớn là do cách tính này, không phải bằng chứng độc lập.) |
| Giữ biến nào, theo chiều nào? | **B. Liên hệ trong từng giai đoạn vận hành** (đã loại xu hướng thời gian, có khoảng tin cậy bootstrap) | Giai đoạn 1: ORP âm hơn đi cùng H₂ cao hơn (ρ = −0,41); nước vào giàu đường/COD hơn đi cùng H₂ cao hơn (ρ = +0,39 / +0,28). Giai đoạn 2: ORP âm hơn đi cùng CH₄ cao hơn nhưng yếu (ρ = −0,24). Ở pilot, pH (cả hai giai đoạn) và sinh khối VSS giai đoạn 1 mới là tín hiệu rõ nhất; chỉ có liên hệ S2 Sugar removal ↔ MPR có ý nghĩa ở cả hai quy mô. |
| Điều kiện vận hành nào tốt nhất? | **C. So sánh trước/sau mỗi thay đổi vận hành** | H₂ cao nhất ở 60 % rỉ đường, pH ≈ 6 (8,6 L/L/d). Có dấu hiệu đánh đổi: CH₄ cao nhất đúng lúc H₂ giảm mạnh. |

Tất cả kết quả trên vẫn chỉ là **giả thuyết**: mỗi quy mô (phòng thí nghiệm 2 L + 2 L, pilot 60 L + 550 L) chỉ có một lần chạy, và nhiều kết quả của phòng thí nghiệm **không lặp lại** ở pilot (xem [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md#quy-mô-phòng-thí-nghiệm-và-quy-mô-pilot)). Bằng chứng mạnh nhất cho sáng chế sẽ là **một lần chạy xác nhận** theo các giả thuyết H1–H9 trong [SENSOR_DESIGN.md](SENSOR_DESIGN.md), ví dụ:

- lắp cảm biến tải hữu cơ online giữa hai bể và so sánh với vận hành thông thường;
- xen kẽ các khối pH 6,0 và 5,5 mà không thay đổi thiết bị.

Trước khi chạy, cần:

- **ghi lại giả thuyết và cách phân tích trước khi có dữ liệu**, để việc xác nhận không bị ảnh hưởng bởi kết quả;
- **ghi thể tích làm việc của cả hai bể**, để tính được năng lượng tổng (H₂ + CH₄) và chứng minh lợi ích thực.

## 6. GRA và SHAP đã được dùng để ưu tiên cảm biến (phần D)

Phần D của [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md) dùng GRA và SHAP để trả lời câu hỏi "biến nào quan trọng nhất, và cảm biến nào cần tích hợp trước". Hai điểm yếu ở mục 3 và 4 đã được xử lý như sau:

| Điểm yếu | Cách xử lý trong phần D |
|---|---|
| GRA không phân biệt dấu | Biến có tương quan âm được lấy đối xứng (x → −x) trước khi tính GRA |
| Biến nằm trong công thức tính sản lượng | Loại hàm lượng H₂, CH₄ và CO₂ giai đoạn 1 (phản chiếu của H₂) khỏi xếp hạng |
| Dữ liệu thiếu | Theo bài báo mẫu (Wang và cộng sự, 2024): các phép phân tích COD/đường được nội suy tuyến tính (`interpolate()` của pandas) trên 78–79 ngày, sản lượng không bao giờ được nội suy; xếp hạng trên 35 ngày đo thực tế được giữ để so sánh (`rank_measured_only`) |
| Thứ hạng không ổn định | 200 lần bootstrap theo khối, báo cáo tỷ lệ lọt top 3; báo cáo độ thống nhất GRA–SHAP |
| SHAP giải thích một mô hình có thể kém | Báo cáo R² của mô hình trên giai đoạn vận hành chưa thấy (HPR: −0,17, yếu; MPR: 0,61, trung bình) |
| Lẫn với xu hướng thời gian | Một cảm biến chỉ được ưu tiên số 1 khi biến của nó **vừa** nằm trong top 3 **vừa** đứng vững trong từng giai đoạn (phần B) |

**Kết quả chính:**

- **Tín hiệu cảm biến quan trọng nhất**: với HPR là các tín hiệu tải hữu cơ (S1 Sugar removal #1, S1 Outlet sugar #2, S1 Inlet sugar #3); với MPR là đầu dò ORP S2 (#1), đã được đo online. Thứ tự cho HPR không ổn định: khi chỉ dùng ngày đo thực tế, ORP S1 đứng #1.
- **Cảm biến cần tích hợp trước**: thiết bị phân tích COD/đường online **giữa hai bể** (đầu ra giai đoạn 1 / đầu vào giai đoạn 2), kèm một thiết bị ở **nguồn cấp** để tính hiệu suất loại bỏ. Các tín hiệu của thiết bị giữa hai bể chiếm 54 % tỷ lệ quan trọng của HPR và 35 % của MPR, và phần A cho thấy không ước lượng được chúng từ các cảm biến hiện có.
- Thiết bị phân tích đầu ra giai đoạn 2 xếp hạng cao với MPR nhưng chỉ do xu hướng, nên cần kiểm chứng trước khi dựa vào.

**Ở quy mô pilot** (29 ngày): tín hiệu quan trọng nhất là S1 COD removal, pH S1, VSS S1 (HPR) và pH S2, COD đầu ra S1, VSS S2 (MPR). Thứ tự các tín hiệu chung **không lặp lại** giữa hai quy mô (ρ = −0,64 với HPR, −0,07 với MPR). Điều duy nhất lặp lại là **thiết bị phân tích COD/đường giữa hai bể là ưu tiên 1 ở cả hai quy mô**. Pilot còn đề xuất thêm cảm biến sinh khối (VSS) giai đoạn 1.

Điều này quan trọng cho hồ sơ sáng chế: **không nên dựa vào một thứ hạng GRA/SHAP cụ thể** làm lập luận, vì nó thay đổi theo lần chạy. Lập luận vững hơn là vị trí cảm biến được chọn nhất quán ở hai quy mô.

Trong hồ sơ sáng chế, kết quả này phù hợp để **giải thích vì sao chọn vị trí cảm biến** trong bản mô tả. Nó vẫn chưa phải bằng chứng hiệu quả: điều đó cần lần chạy xác nhận (H1).

## 7. Cách trình bày GRA và SHAP trong hồ sơ

Nên giữ, với vai trò hỗ trợ:

- Trong bản mô tả, viết một câu như: *"Vị trí cảm biến được chọn dựa trên xếp hạng mức độ quan trọng bằng phân tích quan hệ xám (đã căn chiều) và giải thích mô hình (SHAP), kết hợp với phân tích trong từng giai đoạn vận hành, và được xác nhận bằng thí nghiệm."* Bằng chứng chính vẫn là thí nghiệm xác nhận.
- **Không** viết claim dạng "phương pháp chọn cảm biến bằng GRA". GRA và SHAP là phương pháp đã công bố rộng rãi; dùng chúng cho một bộ dữ liệu mới khó được xem là có trình độ sáng tạo, và một phương pháp phân tích dữ liệu thuần túy có thể bị xếp vào nhóm không được bảo hộ ở nhiều quốc gia.
- Khi trích dẫn thứ hạng GRA, luôn kèm dấu tương quan (r) và kết quả kiểm tra độ nhạy (`gra_sensitivity.csv`), để người đọc không hiểu nhầm thứ hạng là chiều tác động.
- GRA và SHAP vẫn hữu ích cho **bài báo khoa học** hoặc báo cáo nội bộ, nơi mục tiêu là mô tả dữ liệu chứ không phải chứng minh hiệu quả.

## 8. Tóm tắt

- GRA và SHAP: **không cần** cho claims, **không đủ** làm bằng chứng hiệu quả, nhưng **hữu ích để xếp hạng biến và chọn cảm biến tích hợp trước** (phần D).
- Kết quả: cảm biến mới cần tích hợp trước là thiết bị phân tích COD/đường giữa hai bể, ở cả quy mô phòng thí nghiệm và pilot. Thiết bị ở nguồn cấp (phòng thí nghiệm) và cảm biến sinh khối VSS giai đoạn 1 (pilot) là ứng viên tiếp theo. Trong các cảm biến đã có, ORP là chỉ báo rõ nhất ở phòng thí nghiệm và pH là chỉ báo rõ nhất ở pilot; cả hai nên được ghi liên tục.
- Nội dung cần cho sáng chế: vị trí cảm biến, chiều và khoảng giá trị của biến vận hành, và hiệu quả đo được so với vận hành thông thường.
- Bước tiếp theo quan trọng nhất: **thiết kế và thực hiện lần chạy xác nhận** dựa trên H1–H9, tốt nhất ở quy mô pilot với thời gian ≥ 60 ngày và nắp bể kín khí ngay từ đầu.

## Tài liệu liên quan

- [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md) / [SENSOR_DESIGN.md](SENSOR_DESIGN.md): phân tích cảm biến, khoảng giá trị tốt, tác động của thay đổi vận hành, và mức độ quan trọng GRA + SHAP (tiếng Việt / tiếng Anh).
- [FEATURE_GROUP_RESULTS.md](FEATURE_GROUP_RESULTS.md): kết quả GRA, SHAP và so sánh 5 mô hình (tiếng Anh).
- [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md): dự báo CH₄ ngày hôm sau và SHAP của mô hình chuỗi thời gian (tiếng Anh).
- [README.md](README.md): cách chạy và chi tiết phương pháp GRA/SHAP.
