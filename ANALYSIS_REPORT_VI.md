# Sản lượng hydro và metan: phân tích đặc trưng và thiết kế cảm biến

*Bản dịch tiếng Việt của [ANALYSIS_REPORT.md](ANALYSIS_REPORT.md). Tên biến, tên tệp và nhãn trong biểu đồ được giữ nguyên tiếng Anh để khớp với kết quả. Số thập phân dùng dấu phẩy (ví dụ 0,83). Cách chạy mã: [README.md](README.md).*

**Ký hiệu dùng trong tài liệu**

| Ký hiệu | Ý nghĩa |
|---|---|
| S1 / S2 | Giai đoạn 1 (bể sinh H₂) / giai đoạn 2 (bể sinh CH₄) |
| HPR / MPR | Tốc độ sinh hydro / metan (L/L/d) |
| Feature / UseFeature | Hai nhóm biến đầu vào được đánh dấu ở hàng 1 của tệp Excel |
| Combined | Hợp của hai nhóm, đã bỏ các cột trùng thông tin |
| CV | Kiểm định chéo (cross-validation) |
| COD removal / Sugar removal | Phần trăm COD / đường tổng được loại bỏ (không phải nồng độ) |
| Soft sensor | "Cảm biến mềm": mô hình ước lượng một chỉ tiêu khó đo từ tín hiệu online |
| Quy mô phòng thí nghiệm / pilot | Bể 2 L + 2 L / bể 60 L + 550 L |

Báo cáo gồm hai phần chính, theo thứ tự:

1. **Phân tích đặc trưng.** Biến đầu vào nào giải thích HPR (giai đoạn 1) và MPR (giai đoạn 2)? Có cần phân tích riêng hai nhóm `Feature` và `UseFeature` không?
2. **Thiết kế cảm biến.** Tín hiệu và giá trị vận hành nào đi cùng sản lượng cao, và cảm biến vật lý nào nên tích hợp trước trong lần chạy tới?

Phần 3 ngắn trình bày dự báo MPR ngày hôm sau trên cùng dữ liệu theo thời gian.

Mọi tốc độ sản lượng và sai số tính bằng L/L/d (MSE tính bằng (L/L/d)²).

## Tóm tắt

| Câu hỏi | Trả lời trên dữ liệu hiện có |
|---|---|
| Có cần phân tích riêng `Feature` và `UseFeature` không? | **Không.** UseFeature mã hóa lại ba tín hiệu của Feature: pH (dưới dạng ΔpH2), đường và COD (phần trăm loại bỏ thay vì phần trăm còn lại). Bốn biến còn lại của nó là thay đổi theo ngày, gần như không liên quan đến sản lượng cùng ngày (\|r\| ≤ 0,1 ở giai đoạn 1, phòng thí nghiệm). Phân tích nay dùng một tập **Combined**: hợp của hai nhóm, đã bỏ các cột trùng ([§1.2](#12-feature-usefeature-hay-combined)). |
| Combined có tốt hơn không? | Điểm tương đương Feature (R² kiểm định chéo tốt nhất 0,69 so với 0,73 ở giai đoạn 1; 0,79 so với 0,80 ở giai đoạn 2), và cả hai đều rõ ràng tốt hơn UseFeature. Combined được chọn vì chứa mỗi tín hiệu đúng một lần và để xếp hạng tự quyết định, không phải vì điểm cao hơn. |
| Giá trị thay đổi theo ngày (Δ) đóng góp gì so với giá trị mức? | **Không có đóng góp độc lập.** Biến mức giải thích sản lượng (R² 0,74 / 0,80); biến Δ một mình cho ≈ 0 và thêm vào không tăng điểm. Tín hiệu duy nhất của chúng là ΔH₂ → thay đổi HPR, vốn thuộc công thức tính sản lượng ([§1.4](#14-giá-trị-mức-level-và-giá-trị-thay-đổi-theo-ngày-δ)). |
| Biến nào quan trọng (phòng thí nghiệm)? | Giai đoạn 1: hàm lượng H₂, sau đó là sugar removal và hàm lượng CO₂ (SHAP). Giai đoạn 2: ORP, sau đó là COD removal. Các thay đổi theo ngày gần như không đóng góp. |
| Quy mô pilot | 29 ngày. Không mô hình nào dự đoán được HPR pilot khi kiểm định chéo (R² ≈ 0). MPR pilot đạt R² 0,51 (SVM). Phép chia kiểm tra 6 ngày duy nhất cho điểm gây hiểu nhầm. |
| Cảm biến nào trước? | Một **thiết bị phân tích COD/đường (tải hữu cơ) online giữa hai bể**. Đây là ưu tiên 1 ở cả hai quy mô ([§2.5](#25-thứ-tự-ưu-tiên-cảm-biến)). |
| Thông tin giai đoạn 1 có cải thiện dự báo MPR ngày hôm sau không? | Một chút, và chỉ qua chính HPR: MSE kiểm tra 0,0148 so với 0,0247 khi không có nó. Lặp lại MPR hôm nay vẫn là lựa chọn của kiểm định ([Phần 3](#phần-3-dự-báo-metan-ngày-hôm-sau)). |

**Điều này chứng minh được gì.** Mỗi quy mô chỉ có một lần chạy, và mỗi thay đổi vận hành chỉ xảy ra một lần, lẫn với thời gian. Các thứ hạng là **giả thuyết cho thí nghiệm tiếp theo, không phải điểm vận hành đã chứng minh hay hiệu ứng nhân quả** ([§5](#5-hạn-chế)).

## 0. Dữ liệu và tiền xử lý

Tệp `Data/Data-v2.xlsx` chứa hai lần chạy hai giai đoạn.

| Quy mô | Bể phản ứng | Lần chạy được phân tích | Số ngày phân tích COD/đường |
|---|---|---|---:|
| Phòng thí nghiệm | 2 L + 2 L | ngày 0–80 (81 ngày) | 35 |
| Pilot | 60 L + 550 L | lần chạy chính thức, ngày 0–28 (29 ngày); lần khởi động thất bại 5 ngày trước đó bị loại | 15 |

Trang tính pilot giai đoạn 1 ghi tên cột khí là `CH4 conetnt` / `Methane production rate`, nhưng dữ liệu là tỷ lệ H₂ và sản lượng hydro. Bộ đọc dữ liệu đổi tên tiêu đề; giá trị được giữ nguyên.

**Dữ liệu thiếu: một quy tắc duy nhất, trong bước tiền xử lý.** Mọi giá trị trong tệp Excel được dùng đúng như đã ghi. Ghi chú của người vận hành, ví dụ `排氣管線未接，數據缺失` (ngày 58, giai đoạn 1 phòng thí nghiệm), không làm thay đổi hay loại bỏ giá trị nào. Các ô thực sự trống được điền theo cách của bài báo mẫu (Wang và cộng sự, *Int. J. Hydrogen Energy* 68 (2024) 388–397, §2.1):

- **Phương pháp:** `interpolate()` tuyến tính của pandas theo thời gian nuôi cấy, trong từng lần chạy. Không bao giờ nối các lần chạy với nhau.
- **Biến đầu vào:** điền theo chiều tiến mặc định của pandas. Trên thực tế chủ yếu là các phép phân tích phòng thí nghiệm, đo khoảng 2 ngày một lần, nên 44/79 ngày phòng thí nghiệm có giá trị phân tích được nội suy.
- **Sản lượng (Label):** chỉ điền giữa hai ngày có đo, không bao giờ ngoại suy. Trong tệp hiện tại không có giá trị sản lượng nào bị thiếu.
- **Bị loại:** các dòng vẫn thiếu sau khi điền, tức ngày 0–1, trước lần phân tích đầu tiên.

Kết quả là **79 ngày mỗi giai đoạn ở phòng thí nghiệm** (63 huấn luyện / 16 kiểm tra theo phép chia ngẫu nhiên của bài báo, seed 42) và **29 ngày ở pilot** (23 / 6). Giá trị phân tích được nội suy là đường thẳng giữa các lần đo thật, không phải phép đo mới. Mã: [hydrogen_gra/preprocessing.py](hydrogen_gra/preprocessing.py).

# Phần 1. Phân tích đặc trưng

## 1.1 Phương pháp

Quy trình theo bài báo mẫu và thêm hai bước kiểm tra:

- **GRA** (độ quan hệ xám Deng, ξ = 0,5, chuẩn hóa min–max rồi chia cho trung bình). GRA sắp thứ tự các biến. **GRA chỉ được tính trên các dòng huấn luyện**, vì thứ tự này quyết định các tập con (prefix) được chấm điểm trên dòng kiểm tra.
- **SHAP.** Một Random Forest 100 cây được khớp trên dòng huấn luyện, và TreeSHAP giải thích nó theo đơn vị L/L/d.
- **Năm mô hình** (SVM, DT, RF, XGBoost, KNN với 5 láng giềng) cho mọi prefix GRA *k* = 1 … tất cả biến. Đây là phép chia ngẫu nhiên 80/20 theo bài báo, với MinMaxScaler khớp trên dòng huấn luyện.
- **Bổ sung: kiểm định chéo.** Một phép chia kiểm tra ngẫu nhiên gồm 16 (phòng thí nghiệm) hoặc 6 (pilot) ngày quá nhiễu để chọn giữa các tập biến. Vì vậy mỗi tập và mô hình được chấm thêm bằng:
  - **CV 5-fold xáo trộn, lặp 10 lần:** R² trung bình là điểm so sánh chính;
  - **CV 5-fold theo thứ tự thời gian:** các khối ngày liên tiếp, nên một ngày có giá trị phân tích được nội suy không thể được dự đoán từ chính các ngày lân cận của nó. Đây là điểm khắt khe hơn.

## 1.2 Feature, UseFeature hay Combined?

**Nội dung các nhóm trong tệp Excel (giai đoạn 1, phòng thí nghiệm):**

| Tín hiệu | Feature | UseFeature | Combined |
|---|---|---|---|
| Hàm lượng H₂, CO₂ | ✓ | | ✓ |
| pH | ✓ | dưới dạng ΔpH2_normalization = (pH − giá trị tham chiếu) × 100 | ✓ (pH) |
| Đường | Residual sugar % | Sugar removal % = 100 − residual | ✓ (removal %) |
| COD | Residual COD % | COD removal % = 100 − residual | ✓ (removal %) |
| Thay đổi theo ngày ΔH₂, ΔCO₂, ΔpH1, ΔORP | | ✓ | ✓ |

Bộ đọc dữ liệu phát hiện các cột mã hóa lại chính xác (|r| > 0,999 giữa hai biến) và giữ dạng trực tiếp. Các cặp bị loại được ghi trong `analysis.json` (`combined_duplicates_dropped`). Ba cặp trùng này xuất hiện ở mọi trang tính. Ở trang pilot giai đoạn 2, pH và ΔpH2 thậm chí cùng được đánh dấu `Feature`.

**Điểm số** ([feature_set_comparison.csv](results/feature_groups/lab_scale/1st_stage/feature_set_comparison.csv), mỗi thư mục giai đoạn có một tệp):

| Trang tính | Tập biến (số biến) | CV R² tốt nhất (mô hình) | CV R² trung bình của 5 mô hình | CV theo thời gian tốt nhất |
|---|---|---:|---:|---:|
| PTN S1 (HPR) | Feature (5) | **0,73** (SVM) | **0,66** | 0,41 |
| | UseFeature (7) | 0,61 (RF) | 0,52 | 0,12 |
| | Combined (9) | 0,69 (RF) | 0,64 | **0,41** |
| PTN S2 (MPR) | Feature (6) | **0,80** (KNN) | 0,73 | **0,56** |
| | UseFeature (7) | 0,74 (KNN) | 0,69 | 0,55 |
| | Combined (10) | 0,79 (KNN) | **0,75** | 0,53 |
| Pilot S1 (HPR) | cả ba tập | 0,00 đến 0,03 | −0,17 đến −0,31 | < 0 |
| Pilot S2 (MPR) | Feature / UseFeature / Combined | 0,51 / 0,42 / 0,51 (SVM) | 0,21 / 0,11 / 0,21 | 0,23 / 0,13 / 0,22 |

(PTN = phòng thí nghiệm.)

![So sánh các tập biến, giai đoạn 1 phòng thí nghiệm](results/feature_groups/lab_scale/1st_stage/feature_set_comparison.png)

**Cách đọc:**

- **UseFeature yếu nhất** ở mọi trang tính. Các biến riêng của nó, tức thay đổi theo ngày, mang ít thông tin cùng ngày. Phần hữu ích của nó (pH, đường, COD) đã có trong Feature.
- **Combined ≈ Feature.** Chênh lệch (≤ 0,04 ở CV R² tốt nhất) nằm trong độ dao động giữa các lần lặp CV (độ lệch chuẩn 0,01–0,13). Thêm các thay đổi theo ngày không giúp ích, cũng không làm hại rõ ràng.
- **CV theo thời gian thấp hơn nhiều so với CV xáo trộn** (PTN S1: 0,41 so với 0,73). Một phần điểm của CV xáo trộn đến từ các ngày có giá trị phân tích được nội suy mà ngày lân cận nằm trong dữ liệu huấn luyện, và từ xu hướng chậm của lần chạy. Điểm theo thời gian là điểm thực tế cho một lần chạy mới.
- **Pilot.** Không dự đoán được HPR từ các biến này trên 29 ngày. Dù vậy, phép chia kiểm tra 6 ngày theo bài báo cho R² với tất cả biến lên tới 0,59 ở pilot S1, và từ −5,4 đến 0,25 ở pilot S2: **không thể diễn giải một phép chia 6 ngày duy nhất.**

**Quyết định.** Giữ một tập Combined. Phân tích riêng Feature/UseFeature không còn được tạo; bảng so sánh trên được giữ làm bằng chứng.

## 1.3 Biến nào quan trọng (Combined, phòng thí nghiệm)

Tệp: [results/feature_groups/lab_scale/1st_stage/Combined/](results/feature_groups/lab_scale/1st_stage/Combined/) và `2nd_stage/Combined/`.

| Giai đoạn | Thứ tự GRA (dòng huấn luyện) | \|SHAP\| trung bình (L/L/d), các biến đầu |
|---|---|---|
| S1 → HPR | Hàm lượng H₂ 0,885, pH 0,836, Sugar removal 0,828, COD removal 0,818, ΔH₂ 0,780, ΔpH1, ΔORP, ΔCO₂, hàm lượng CO₂ 0,678 | **Hàm lượng H₂ 1,82**, Sugar removal 0,62, hàm lượng CO₂ 0,24, COD removal 0,15; các biến khác ≤ 0,06 |
| S2 → MPR | COD removal 0,992, pH 0,989, ΔH₂, ΔCH₄, ΔpH1, ΔORP, hàm lượng CH₄, Sugar removal, hàm lượng H₂ 0,957, ORP 0,955 | **ORP 0,224**, COD removal 0,085; các biến khác ≤ 0,02 |

![SHAP giai đoạn 1](results/feature_groups/lab_scale/1st_stage/Combined/shap_beeswarm.png)

**Cách đọc:**

- **Giai đoạn 1.** Hàm lượng H₂ chiếm ưu thế. Nó một phần là công thức của chính biến mục tiêu (HPR = lưu lượng khí × tỷ lệ H₂ ÷ thể tích), nên tầm quan trọng của nó là điều dễ hiểu, không phải một lời giải thích độc lập (vì vậy Phần 2 loại nó ra). Tiếp theo là các tín hiệu tải hữu cơ: sugar removal và COD removal.
- **Giai đoạn 2.** ORP và COD removal mang gần như toàn bộ thông tin của mô hình.
- **GRA và SHAP không thống nhất.** GRA Deng không phân biệt dấu. Nó xếp ORP cuối cùng ở giai đoạn 2 và hàm lượng CO₂ cuối cùng ở giai đoạn 1, dù cả hai tương quan mạnh (âm) với sản lượng. Các độ quan hệ của giai đoạn 2 chỉ cách nhau 0,037, nên thứ tự GRA ở đó gần như ngẫu nhiên. GRA chỉ dùng min–max cũng chỉ thống nhất ở mức vừa phải (Spearman 0,60 với S1, 0,53 với S2; `gra_sensitivity.csv`). **Không nên dùng riêng thứ tự GRA.**

**Quét prefix theo bài báo** (`r2_table.csv`; 16 ngày kiểm tra ngẫu nhiên, dùng lại cho mọi prefix):

- **Giai đoạn 1:** 4 biến GRA đầu tiên (hàm lượng H₂, pH, sugar removal và COD removal) đạt R² 0,79–0,85 với SVM, DT và RF. Cả 9 biến cho 0,59–0,81.
- **Giai đoạn 2:** 7 biến cho R² 0,84 (SVM, KNN). Cả 10 biến cho 0,50–0,82 (KNN tốt nhất, MSE 0,0125).

Vì các dòng kiểm tra được dùng lại để chọn *k*, prefix tốt nhất chỉ mang tính mô tả, không phải tập tối thiểu đã được kiểm chứng.

## 1.4 Giá trị mức (level) và giá trị thay đổi theo ngày (Δ)

Trong tệp Excel, nhóm `UseFeature` được dự định là góc nhìn thay đổi (Δ), còn `Feature` là góc nhìn giá trị mức. Nói chính xác, UseFeature còn chứa hai giá trị mức (removal %) và ΔpH2_normalization, vốn là pH trừ một giá trị tham chiếu cố định, tức cũng là một giá trị mức. Vì vậy phân tích này chia tập Combined theo bản chất của từng biến:

- **Level:** giá trị trong ngày: hàm lượng khí, pH, ORP, sugar removal % và COD removal %.
- **Delta:** hôm nay trừ hôm qua: ΔH₂ (hoặc ΔCH₄), ΔCO₂, ΔpH1, ΔORP.

**Câu hỏi.** Biến Delta đóng góp gì thêm ngoài các biến Level? Mỗi tập (Level, Delta, Level + Delta) được chấm điểm, với năm mô hình theo CV 5 × 5-fold và CV theo thời gian, cho hai mục tiêu:

- **mức sản lượng** cùng ngày, như ở §1.2–1.3;
- **thay đổi sản lượng theo ngày** (hôm nay trừ hôm qua), là đại lượng mà một biến thay đổi mô tả một cách tự nhiên.

Biến thể thứ hai bỏ hàm lượng của chính khí được sinh ra và thay đổi của nó (H₂ ở giai đoạn 1, CH₄ ở giai đoạn 2), vì sản lượng = lưu lượng khí × hàm lượng.

Tệp: `delta_contribution.csv/.png`, `delta_contribution_models.csv` và `delta_correlation.csv` trong mỗi thư mục giai đoạn, ví dụ [giai đoạn 1 PTN](results/feature_groups/lab_scale/1st_stage/delta_contribution.csv).

| PTN, CV R² tốt nhất | Level | Delta | Level + Delta | Tỷ phần SHAP của Delta |
|---|---:|---:|---:|---:|
| S1, mức sản lượng | **0,74** | −0,05 | 0,70 | 7 % |
| S1, thay đổi theo ngày | −0,06 | **0,33** | 0,28 | 74 % |
| S1, thay đổi theo ngày, bỏ hàm lượng H₂ / ΔH₂ | −0,20 | −0,21 | −0,24 | — |
| S2, mức sản lượng | **0,80** | 0,03 | 0,79 | 10 % |
| S2, thay đổi theo ngày | −0,12 | 0,09 | −0,16 | 56 % |

![Biến Level và Delta, giai đoạn 1 PTN](results/feature_groups/lab_scale/1st_stage/delta_contribution.png)

**Phát hiện:**

1. **Mức sản lượng chỉ được giải thích bởi biến Level.** Một mình các biến Delta cho R² ≈ 0 ở cả hai giai đoạn. Thêm chúng vào biến Level không làm tăng điểm (0,74 → 0,70 và 0,80 → 0,79). Random Forest chỉ dành cho chúng 7–10 % mức độ quan trọng SHAP.
2. **Thay đổi giải thích thay đổi, nhưng chỉ qua công thức.** Ở giai đoạn 1 PTN, các biến Delta dự đoán được thay đổi HPR theo ngày (R² 0,33; 0,22 theo thời gian). Điều này hoàn toàn đến từ ΔH₂ (r = +0,75 với thay đổi HPR), tức thay đổi của một thừa số trong chính HPR. Khi bỏ ΔH₂ và hàm lượng H₂, không biến nào dự đoán được thay đổi theo ngày (R² < 0).
3. **Các Delta của quá trình không mang tín hiệu cùng ngày.** ΔCO₂, ΔpH1 và ΔORP có |r| ≤ 0,17 với sản lượng và với thay đổi của nó, ở cả giai đoạn 1 và 2.
4. **Pilot:** không tập nào giải thích được thay đổi theo ngày, và biến Delta không thêm gì vào mô hình mức (pilot S2: Level 0,51, Level + Delta 0,48).

**Vì sao.** Hiệu số theo ngày giữ lại nhiễu đo của hai ngày nhưng loại bỏ trạng thái thay đổi chậm của bể phản ứng, vốn là thứ sản lượng đi theo. Giá trị mức của pH, ORP và tải hữu cơ mô tả trạng thái đó. Một thay đổi quá trình như bước thay đổi pH thể hiện trong sản lượng qua nhiều ngày, không phải bằng một bước nhảy tương ứng trong cùng ngày.

**Hệ quả.** Giữ các biến Level làm tập đầu vào cốt lõi. Các cột Δ có thể ở lại trong Combined (chúng không gây hại nhiều) nhưng không nên kỳ vọng chúng thêm thông tin. Nếu muốn dùng thay đổi, hãy dùng cho một mục tiêu thay đổi với độ trễ phù hợp, ví dụ dự báo ngày hôm sau ở Phần 3. Ở đó các thay đổi quá trình thượng nguồn cũng không giúp ích.

## 1.5 Phần 1 chứng minh được gì và không chứng minh được gì

- Nó cho thấy **tín hiệu nào đã ghi nhận biến động cùng với sản lượng cùng ngày trong lần chạy này**. Đây là góc nhìn soft sensor (ước lượng hiện tại), không phải dự báo.
- Phép nội suy chạy trên toàn chuỗi trước khi chia ngẫu nhiên, nên điểm CV xáo trộn bị lạc quan; CV theo thời gian cho thấy mức lạc quan đó.
- **ORP giai đoạn 1 ở phòng thí nghiệm không được đánh dấu trong nhóm nào**, dù ORP là tín hiệu giai đoạn 1 quan trọng trong Phần 2; chỉ ΔORP được đánh dấu. Khuyến nghị đánh dấu `ORP (mV)` làm biến đầu vào cho giai đoạn 1.

# Phần 2. Thiết kế cảm biến

Phần 2 làm việc với **tín hiệu cảm biến vật lý** thay vì các nhóm trong tệp Excel. Nó bổ sung các phép đo không được đánh dấu (COD và đường đầu vào/đầu ra, ORP, khí sinh học, thông số vận hành) và gắn mỗi tín hiệu với cảm biến sẽ cung cấp nó. Toàn bộ kết quả: [results/sensor_design/](results/sensor_design/), mỗi quy mô một thư mục, cộng thêm `scale_comparison/`. Mỗi quy mô cũng có một bộ dữ liệu giám sát, `sensor_dataset.csv`/`.xlsx`, chứa mọi tín hiệu theo ngày cùng cảm biến của nó, và cờ cho biết giá trị là đo thật hay nội suy.

**Bản đồ cảm biến** ([sensor_catalog.py](hydrogen_gra/sensor_catalog.py)):

| Cảm biến | Vị trí | Hiện tại | Tín hiệu |
|---|---|---|---|
| Đầu dò pH, ORP của S1 / S2 | trong bể | online | pH, ORP |
| Thiết bị phân tích khí + lưu lượng kế S1 / S2 | đường khí | online | tỷ lệ các khí, tốc độ khí sinh học, **HPR / MPR (đầu ra)** |
| Thiết bị phân tích COD/đường ở nguồn cấp | đầu vào giai đoạn 1 | phân tích PTN | Inlet sugar, Inlet COD |
| Thiết bị phân tích COD/đường giữa hai bể | đầu ra giai đoạn 1 = đầu vào giai đoạn 2 | phân tích PTN | S1 Outlet sugar/COD, và cùng các thiết bị khác là removal % của S1 và S2 |
| Thiết bị phân tích COD/đường đầu ra giai đoạn 2 | đầu ra giai đoạn 2 | phân tích PTN | S2 Outlet sugar/COD |
| Đầu dò nhiệt độ, VSS (sinh khối) | trong bể | chỉ ở pilot | Nhiệt độ (online), VSS (phân tích PTN) |

**Các giai đoạn vận hành ở phòng thí nghiệm** (lấy từ ghi chú trong tệp Excel, kiểm tra khi chạy): khởi động (ngày 0–12); HRT S2 144 h (13–19); 20 % rỉ đường (20–36); 40 % (37–50); 60 % với pH S1 ≈ 6 (51–65); sự cố đường cấp liệu (66–68); 60 % với pH S1 5,5 (69–80).

![Sản lượng qua các giai đoạn vận hành ở phòng thí nghiệm](results/sensor_design/lab_scale/operating_periods_timeline.png)

## 2.1 A. Cảm biến online có thay thế được phân tích phòng thí nghiệm không?

Với mỗi chỉ tiêu COD/đường, mô hình Ridge và Random Forest ước lượng chỉ tiêu đó từ các tín hiệu online cùng ngày. Chúng được kiểm tra trên một giai đoạn vận hành chưa thấy và trên các ngày sau ngày 65. Mốc so sánh là dùng lại kết quả phòng thí nghiệm gần nhất.

- **Phòng thí nghiệm: không.** Mọi soft sensor đều kém hơn kết quả gần nhất (tỷ số MAE 1,23–6,56).
- **Pilot: không, với COD** (tỷ số ≥ 0,98). Với đường đầu ra giai đoạn 1, mô hình rừng tốt hơn kết quả gần nhất (0,57–0,64), nhưng chỉ trên 4–9 ngày kiểm tra.

Vì vậy tải hữu cơ chuyển giữa hai bể **phải được đo trực tiếp**.

![Hiệu năng soft sensor](results/sensor_design/lab_scale/soft_sensor_performance.png)

## 2.2 B. Giá trị nào đi cùng sản lượng cao?

Tương quan Spearman **trên toàn lần chạy** được so sánh với tương quan **trong từng giai đoạn**, tính sau khi trừ trung bình của mỗi giai đoạn vận hành. Khoảng tin cậy trong giai đoạn là bootstrap theo khối 95 %. Chỉ tín hiệu có khoảng trong giai đoạn không chứa 0 mới là ứng viên; tín hiệu chỉ đi theo xu hướng của lần chạy thì không.

| Mục tiêu | Tín hiệu | ρ trong giai đoạn (khoảng 95 %) | ρ toàn lần chạy | Mức bằng chứng |
|---|---|---:|---:|---|
| HPR | **ORP S1** | −0,41 (−0,60 đến −0,12) | −0,38 | Ứng viên: ORP càng âm ↔ càng nhiều H₂ |
| HPR | **S1 Inlet sugar** / Inlet COD | +0,39 / +0,28 | +0,14 / +0,17 | Ứng viên: nguồn cấp đậm đặc hơn ↔ nhiều H₂ hơn |
| HPR | S1 COD removal | +0,32 (+0,05 đến +0,50) | +0,53 | Ứng viên |
| HPR | S1 Outlet sugar / Sugar removal | +0,41 / −0,27 | −0,17 / +0,26 | Đứng vững, ngược với xu hướng |
| HPR | pH S1 | +0,10 (−0,06 đến +0,34) | +0,40 | Yếu |
| MPR | **ORP S2** | −0,24 (−0,53 đến −0,06) | −0,80 | Ứng viên (yếu) |
| MPR | HPR (cùng ngày) | +0,26 (+0,02 đến +0,46) | −0,31 | Đứng vững, ngược với xu hướng |
| MPR | S2 COD removal, S2 Outlet COD, pH S2 | khoảng chứa 0 | ±0,72–0,86 | **Chỉ theo xu hướng**: không phải điểm vận hành |

Ứng viên ở pilot: pH S1 (+0,29) và VSS S1 (+0,64) với HPR; pH S2 (+0,51) và S1 Outlet COD (+0,56) với MPR. Liên hệ duy nhất đứng vững trong giai đoạn ở cả hai quy mô là S2 sugar removal ↔ MPR (âm).

![Liên hệ với HPR](results/sensor_design/lab_scale/good_range_association_HPR.png)

## 2.3 C. Các thay đổi vận hành đã tác động thế nào?

| Giai đoạn (PTN) | HPR (khoảng 95 %) | MPR |
|---|---|---|
| 40 % rỉ đường | 6,66 (6,28–7,01) | 0,93 |
| **60 % rỉ đường, pH S1 ≈ 6** | **8,64** (8,33–9,12) | 0,92 |
| Sự cố đường cấp liệu (3 ngày) | 2,06 | 1,07 |
| 60 % rỉ đường, pH S1 5,5 | **1,52** (1,19–1,91) | **1,21** |

- **Điều kiện H₂ tốt nhất:** 60 % rỉ đường ở pH ≈ 6. Tăng rỉ đường từ 40 lên 60 % làm HPR tăng 15 %.
- **Sự cố đường cấp liệu:** HPR giảm 84 %. Việc đổi pH xuống 5,5 diễn ra 3 ngày sau đó, nên **không tách được tác động của pH khỏi sự cố**.
- **Đánh đổi giữa hai giai đoạn:** MPR cao nhất đúng lúc sản lượng H₂ giai đoạn 1 sụp đổ, gợi ý rằng đường chưa chuyển hóa đã sang giai đoạn 2.
- **Pilot:** bịt kín nắp bể bị rò làm HPR đo được tăng 67 %, một phần là do phép đo được phục hồi. Sau đó HPR giảm từ ngày 14 khi dùng 0,25 ml/L chất chống bọt; liều này được giảm vào ngày 22 *vì* sự sụt giảm đó.

## 2.4 D. Tín hiệu nào quan trọng nhất? (GRA + SHAP)

Cả hai mục tiêu được xếp hạng trên 79 ngày phòng thí nghiệm (phân tích được nội suy như §0). Xếp hạng kết hợp hai phương pháp:

- **GRA có căn chiều.** Tín hiệu có quan hệ âm được lấy đối xứng trước, khắc phục vấn đề dấu ở §1.3.
- **SHAP** của một mô hình rừng nhỏ.

Hàm lượng H₂/CH₄ và hàm lượng CO₂ giai đoạn 1 bị loại vì chúng định nghĩa sản lượng. **Tỷ lệ quan trọng %** là điểm trung bình đã chuẩn hóa.

| Hạng | Tín hiệu HPR (cảm biến) | Tỷ lệ | Hạng chỉ trên ngày đo thật | Tín hiệu MPR (cảm biến) | Tỷ lệ |
|---:|---|---:|---:|---|---:|
| 1 | S1 Sugar removal (thiết bị nguồn cấp + giữa hai bể) | 19,6 % | 3 | **ORP S2** (đầu dò ORP S2) | 18,2 % |
| 2 | S1 Outlet sugar (thiết bị giữa hai bể) | 14,0 % | 5 | S2 Outlet COD (thiết bị đầu ra S2) | 12,8 % |
| 3 | **ORP S1** (đầu dò ORP S1) | 12,2 % | **1** | S2 COD removal | 10,9 % |
| 4 | S1 Inlet sugar (thiết bị nguồn cấp) | 12,1 % | 6 | HPR (cùng ngày) | 9,6 % |
| 5 | pH S1 | 11,3 % | 2 | pH S1 | 8,9 % |

**Độ tin cậy:**

- **Xếp hạng HPR: yếu.**
  - GRA và SHAP không thống nhất (ρ = −0,52).
  - Mô hình rừng thất bại trên giai đoạn chưa thấy (R² −0,16).
  - Thứ tự thay đổi khi chỉ dùng ngày đo thật (ρ = +0,57).
  - Cách đọc vững chắc là "các tín hiệu tải hữu cơ cùng ORP S1", không phải một thứ tự chính xác.
- **Xếp hạng MPR: trung bình.**
  - Top 4 giống nhau khi chỉ dùng ngày đo thật (ρ = +0,90).
  - Mô hình rừng giữ R² 0,61 trên giai đoạn chưa thấy.
  - S2 Outlet COD và S2 COD removal chỉ theo xu hướng (phần B).
- **Pilot.**
  - HPR: S1 COD removal, pH S1, VSS S1.
  - MPR: pH S2, S1 Outlet COD, VSS S2.
  - Các tín hiệu chung xếp theo thứ tự không liên quan giữa hai quy mô (ρ = −0,68 với HPR, −0,07 với MPR), nên mọi xếp hạng là đặc thù của lần chạy đó.

![Mức độ quan trọng của tín hiệu cảm biến với HPR](results/sensor_design/lab_scale/feature_importance_HPR.png)

## 2.5 Thứ tự ưu tiên cảm biến

Một cảm biến chỉ là **ưu tiên 1** khi đủ ba điều kiện:

1. một tín hiệu của nó nằm trong top 3 của HPR hoặc MPR;
2. tín hiệu đó đứng vững trong từng giai đoạn vận hành (phần B);
3. nó chưa được đo online.

| Ưu tiên | Quy mô phòng thí nghiệm | Quy mô pilot |
|---|---|---|
| **1. Tích hợp trước** | **Thiết bị phân tích COD/đường giữa hai bể**: 54 % tỷ lệ quan trọng của HPR và 35 % của MPR; không thể thay bằng soft sensor (A). **Thiết bị phân tích COD/đường ở nguồn cấp**: cần để tính removal %; S1 Inlet sugar đứng vững trong giai đoạn | **Thiết bị phân tích COD/đường giữa hai bể**: 44 % HPR / 34 % MPR. **Cảm biến VSS (sinh khối) giai đoạn 1**: VSS S1 đứng vững trong giai đoạn (ρ = +0,64) |
| 2. Đã online: ghi liên tục | Đầu dò ORP S2 (MPR #1), đầu dò ORP S1 (HPR #3, #1 trên ngày đo thật) | Đầu dò pH S1 và S2 (HPR #2, MPR #1) |
| 3. Do xu hướng: cần kiểm chứng trước | Thiết bị phân tích đầu ra giai đoạn 2 | Thiết bị nguồn cấp (nguồn cấp không đổi), VSS S2 |
| 4. Thấp hơn | Đầu dò pH, thiết bị phân tích khí + lưu lượng kế (vẫn cần để đo sản lượng) | Đầu dò ORP và nhiệt độ, thiết bị phân tích khí |

![Thứ tự ưu tiên cảm biến](results/sensor_design/lab_scale/sensor_priority.png)

**Kết luận.** Ba góc nhìn độc lập chỉ cùng một điểm đo, **tải hữu cơ rời giai đoạn 1 và đi vào giai đoạn 2**:

- mức độ quan trọng (D);
- liên hệ trong từng giai đoạn (B);
- các soft sensor thất bại (A).

Đây cũng là cảm biến ưu tiên 1 duy nhất ở cả hai quy mô. Nếu chỉ thêm được một cảm biến mới, đó nên là thiết bị phân tích COD (hoặc đường/tải hữu cơ) online giữa hai bể. Các đầu dò pH và ORP hiện có nên được ghi liên tục thay vì mỗi ngày một lần.

## 2.6 Quy mô phòng thí nghiệm và quy mô pilot

Tệp: [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/).

- **Giai đoạn 1 tương tự nhau** ở hai quy mô: tỷ lệ H₂ 38 %, sugar removal ≈ 90 %. Pilot sinh khoảng một nửa lượng H₂ trên mỗi lít (3,40 so với 6,71 L/L/d) và kém khử hơn (ORP S1 −465 so với −529 mV).
- **Giai đoạn 2 khác nhau nhiều nhất.** Pilot loại bỏ ít COD hơn nhiều (25 % so với 64 %) và ít đường hơn (42 % so với 82 %), và tỷ lệ CH₄ thấp hơn (53 % so với 64 %). Vi sinh còn non (29 ngày), bể lớn hơn và rò rỉ khi khởi động là các nguyên nhân có thể; dữ liệu không tách được chúng.
- **Điều lặp lại:** thiết bị phân tích giữa hai bể là ưu tiên 1, và "cảm biến online không thay được thiết bị phân tích COD". **Điều không lặp lại:** thứ tự quan trọng của các tín hiệu chung.
- **Một điều chỉnh.** Liên hệ theo ngày giữa S1 outlet COD và S2 COD removal (r = +0,79) phần lớn là do số học: COD đầu vào giai đoạn 2 trong tệp Excel *chính là* COD đầu ra giai đoạn 1.

# Phần 3. Dự báo metan ngày hôm sau

**Câu hỏi.** Vào cuối ngày *t*, thông tin giai đoạn 1 có cải thiện dự báo MPR giai đoạn 2 của ngày *t*+1 không?

**Thiết kế.**

- **Dữ liệu:** chỉ quy mô phòng thí nghiệm. Lần chạy pilot 29 ngày quá ngắn (`results/coupled_timeseries/pilot_scale/Combined/not_run.json`).
- **Đầu vào:** chỉ dữ liệu đã có đến ngày *t*. Các phép phân tích được giữ nguyên từ lần đo gần nhất, không nội suy.
- **Kiểm định:** kiểm định tiến trên 60 ngày phát triển.
- **Kiểm tra:** 15 ngày cuối (66–80), giữ nguyên không chạm đến.
- **Các phương án so sánh:**
  - persistence (lặp lại MPR hôm nay);
  - lịch sử MPR;
  - tín hiệu Combined của giai đoạn 2;
  - tín hiệu giai đoạn 2 cộng thêm **HPR** thượng nguồn, tín hiệu **quá trình** giai đoạn 1, hoặc **cả hai**;
  - một tập chọn theo mức độ quan trọng từ cả hai giai đoạn.

Tệp: [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/).

| Tập đầu vào (mô hình tốt nhất theo kiểm định) | MSE kiểm định | MSE kiểm tra | R² kiểm tra | so với persistence |
|---|---:|---:|---:|---:|
| **Persistence** (được kiểm định chọn) | **0,0133** | 0,0181 | −0,07 | — |
| Lịch sử MPR (Ridge) | 0,0681 | 0,0164 | 0,03 | +9 % |
| Giai đoạn 2 (Ridge) | 0,0871 | 0,0247 | −0,46 | −36 % |
| **+ HPR** (Ridge, trễ 3 ngày) | 0,0804 | **0,0148** | **0,12** | **+18 %** |
| + Quá trình (Ridge) | 0,0686 | 0,1520 | −7,99 | −740 % |
| + Cả hai (Ridge) | 0,0609 | 0,1596 | −8,45 | −782 % |
| Chọn S1+S2 (ORP S2, hàm lượng H₂ S2) | 0,0674 | 0,0167 | 0,01 | +8 % |

![MSE kiểm tra theo tập đầu vào](results/coupled_timeseries/lab_scale/Combined/test_mse_comparison.png)

**Cách đọc:**

- **Persistence vẫn là lựa chọn của kiểm định.** Ở fold kiểm định đầu tiên, các mô hình học chỉ được huấn luyện trên 14 ngày, nên sai số kiểm định của chúng bị đẩy lên cao.
- **HPR thượng nguồn giúp một chút.** Nó giảm sai số kiểm tra so với Giai đoạn 2 một lượng 0,0098 (khoảng bootstrap theo khối 0,0069–0,0152), phù hợp với liên hệ cùng ngày trong từng giai đoạn ở §2.2.
- **Tín hiệu quá trình giai đoạn 1 làm dự báo kém đi nhiều.** Giai đoạn kiểm tra là một chế độ vận hành mới: MPR cao hơn bao giờ hết, trong khi sugar removal và HPR giai đoạn 1 đã sụp đổ (§2.3). Các mô hình học quan hệ của giai đoạn phát triển nên ngoại suy và dự báo thấp hơn trung bình khoảng 0,34 L/L/d.
- **Ngày chưa quan sát tiếp theo (81)** được dự báo 1,223 L/L/d, chính là giá trị persistence.

Một lần chạy và 15 ngày kiểm tra có tương quan với nhau không đủ để xác lập một tập đo tối thiểu đáng tin cậy.

# 4. Giả thuyết cho lần chạy tiếp theo

Hãy ghi lại các giả thuyết, cùng phương pháp phân tích, **trước khi** lần chạy tiếp theo bắt đầu, để việc xác nhận không bị ảnh hưởng bởi kết quả kiểm tra.

| # | Giả thuyết | Cách kiểm tra | Bằng chứng ở đây |
|---|---|---|---|
| H1 | Thiết bị phân tích tải hữu cơ online giữa hai bể mang thông tin mà các cảm biến hiện tại không có | Lắp đặt cùng với phân tích PTN hằng ngày; kiểm tra độ khớp và liệu nó có cải thiện dự báo MPR ngày hôm sau so với persistence | 2.1, 2.4, 2.5; ưu tiên 1 ở cả hai quy mô |
| H2 | pH S1 6,0 cho nhiều H₂ hơn pH 5,5 ở 60 % rỉ đường | Luân phiên các khối pH ≥ 7 ngày, mỗi khối lặp lại, không thay đổi thiết bị | 8,64 so với 1,52 L/L/d, lẫn với sự cố đường cấp liệu |
| H3 | ORP S1 càng âm cho thấy càng nhiều H₂ | Ghi ORP liên tục; kiểm tra xem nó có đi trước HPR không | ρ trong giai đoạn −0,41; HPR #1 trên ngày đo thật; cùng chiều ở pilot (không có ý nghĩa thống kê) |
| H4 | Nguồn cấp đậm đặc hơn làm tăng H₂ trong cùng một điều kiện vận hành | Các bậc nồng độ nguồn cấp ở tỷ lệ rỉ đường và pH không đổi | Inlet sugar ρ +0,39 |
| H5 | Chuyển hóa thấp ở giai đoạn 1 làm tăng CH₄ ở giai đoạn 2 (cơ chất chuyển sang) | Thay đổi mức chuyển hóa giai đoạn 1; đo cân bằng năng lượng của cả hai giai đoạn | MPR cao nhất trong giai đoạn HPR thấp |
| H6 | ORP S2 càng âm cho thấy càng nhiều CH₄ | Như H3, cho giai đoạn 2 | ρ trong giai đoạn −0,24; MPR #1 (chỉ ở PTN) |
| H7 | Sinh khối (VSS) giai đoạn 1 đi theo sản lượng H₂ | VSS hằng ngày cùng một cảm biến sinh khối online thử nghiệm ở pilot | Pilot ρ +0,64 |
| H8 | Chất chống bọt silicon ở 0,25 ml/L ức chế sinh H₂ | Luân phiên liều chống bọt khi nắp bể kín | HPR pilot giảm từ ngày 14; lẫn với thời gian |
| H9 | Hiệu suất giai đoạn 2 ở pilot bị giới hạn bởi thời gian khởi động | Chạy pilot ≥ 60 ngày với nguồn cấp không đổi | S2 COD removal ở pilot 25 % sau 29 ngày |

Về sáng chế, xem [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md): xếp hạng GRA/SHAP giải thích lý do chọn vị trí cảm biến, nhưng bằng chứng cần có là một lần chạy xác nhận (H1).

# 5. Hạn chế

- **Mỗi quy mô một lần chạy.** Mỗi thay đổi vận hành chỉ xảy ra một lần, theo thứ tự cố định. Khác biệt giữa PTN và pilot không chỉ do quy mô.
- **Phân tích thưa.** Chỉ có 35 ngày phân tích ở PTN và 15 ở pilot. Giá trị nội suy là đường thẳng và làm lợi cho các tín hiệu phân tích trong điểm của phép chia ngẫu nhiên và trong SHAP. Hãy so sánh với CV theo thời gian và `rank_measured_only`.
- **Thành phần khí một phần là chính biến mục tiêu.** HPR = lưu lượng khí × tỷ lệ H₂. Phần 1 giữ hàm lượng H₂ như được đánh dấu trong tệp Excel; Phần 2 loại nó ra.
- **Lần chạy pilot ngắn** (29 ngày). Điểm ML của nó không diễn giải được, và không thể dự báo ngày hôm sau.
- **Giả định về tiêu đề pilot.** Cột `CH4` giai đoạn 1 được đọc là H₂; cần người phụ trách thí nghiệm xác nhận.
- **Khoảng bootstrap** chỉ mang tính khám phá: các khối 3 ngày được coi là độc lập, và việc chọn giai đoạn hay ngưỡng không được tính đến.

# 6. Bản đồ tệp

| Thư mục | Nội dung |
|---|---|
| [results/feature_groups/](results/feature_groups/)`<scale>/<stage>/` | `feature_set_comparison.csv/.png` (Feature, UseFeature và Combined), `delta_contribution.csv/.png` (biến mức và biến Δ), và `Combined/` gồm: biểu đồ và độ nhạy GRA, SHAP beeswarm, một biểu đồ phân tán cho mỗi biến, bảng và đường cong R²/MSE theo prefix, biểu đồ kiểm tra cho từng mô hình, biểu đồ cột R², dòng thời gian 3D, CSV dự đoán |
| [results/sensor_design/](results/sensor_design/)`<scale>/` | Bộ dữ liệu giám sát, soft sensor (A), khoảng giá trị tốt (B), giai đoạn và thay đổi vận hành (C), mức độ quan trọng GRA + SHAP và ưu tiên cảm biến (D), `provenance.json` |
| [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/) | PTN và pilot: thiết kế, phân bố tín hiệu, so sánh mức độ quan trọng và ưu tiên, liên hệ giữa hai giai đoạn |
| [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/) | Dự báo MPR ngày hôm sau: chỉ số kiểm định và kiểm tra, dòng thời gian, chẩn đoán độ trễ và tự tương quan, lợi ích bootstrap, SHAP, tương quan giữa hai giai đoạn |
| `results/run_manifest.json` | Mã băm nguồn, phiên bản, thời gian chạy và số lượng tệp |

Mô hình và thông tin nguồn gốc nội bộ (`analysis.json`, `machine_learning.json`, `provenance.json`) nằm trong `.analysis/`.
