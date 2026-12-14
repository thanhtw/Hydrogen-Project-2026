# Sản lượng hydro và metan trong quá trình kỵ khí hai giai đoạn: xếp hạng đặc trưng, học máy, dự báo chuỗi thời gian và thiết kế cảm biến

*Bản dịch tiếng Việt của [ANALYSIS_REPORT.md](ANALYSIS_REPORT.md). Tên biến, tên tệp và nhãn trong biểu đồ được giữ nguyên tiếng Anh để khớp với kết quả. Số thập phân dùng dấu phẩy (ví dụ 0,83). Cách chạy mã: [README.md](README.md). Mọi con số dưới đây do `python -m hydrogen_gra.pipeline` tạo ra và có thể truy lại theo tệp CSV được nêu bên cạnh.*

**Ký hiệu dùng trong tài liệu**

| Ký hiệu | Ý nghĩa |
|---|---|
| S1 / S2 | Giai đoạn 1 (bể sinh H₂) / giai đoạn 2 (bể sinh CH₄) |
| HPR / MPR | Tốc độ sinh hydro / metan (L khí trên L bể mỗi ngày, L/L/d) |
| Combined | Tập biến đầu vào duy nhất của dự án (§2.2) |
| Level / Δ | Giá trị mức trong ngày / thay đổi theo ngày (hôm nay − hôm qua) |
| CV | Kiểm định chéo (cross-validation) |
| COD removal / Sugar removal | Phần trăm COD / đường tổng được loại bỏ (không phải nồng độ) |
| Soft sensor | "Cảm biến mềm": mô hình ước lượng một chỉ tiêu khó đo từ tín hiệu online |
| Quy mô phòng thí nghiệm (PTN) / pilot | Bể 2 L + 2 L / bể 60 L + 550 L |

## Tóm tắt

Quá trình phân hủy kỵ khí hai giai đoạn nước thải rỉ đường được vận hành ở quy mô phòng thí nghiệm (2 L + 2 L, 81 ngày) và pilot (60 L + 550 L, 29 ngày). Giai đoạn 1 sinh hydro (HPR) và giai đoạn 2 sinh metan (MPR). Mỗi giai đoạn được mô tả bằng một tập đầu vào duy nhất, gọi là **Combined**: thành phần khí, pH, thế oxy hóa–khử (ORP), phần trăm loại bỏ đường và COD, và thay đổi theo ngày của chúng. Mỗi giai đoạn có 8–10 biến.

Các biến được xếp hạng bằng phân tích quan hệ xám (GRA) và SHAP. Năm mô hình hồi quy (SVM, DT, RF, XGBoost, KNN) được đánh giá trên một phép chia kiểm tra ngẫu nhiên, bằng kiểm định chéo xáo trộn lặp lại và bằng kiểm định chéo theo thời gian. Một dự báo nhân quả MPR ngày hôm sau từ dữ liệu giai đoạn 1 và 2 được kiểm tra trên 15 ngày giữ lại.

Ở quy mô PTN, tập Combined giải thích tốt sản lượng cùng ngày: R² kiểm định chéo đạt 0,69 cho HPR (RF) và 0,79 cho MPR (KNN). R² theo thời gian thấp hơn, 0,41 (XGBoost) và 0,53 (RF). Hàm lượng H₂ (61 % mức quan trọng SHAP) và sugar removal (21 %) chi phối HPR; ORP (60 %) và COD removal (23 %) chi phối MPR. Các biến thay đổi theo ngày không thêm thông tin độc lập.

Lần chạy pilot quá ngắn để có mô hình tin cậy: R² kiểm định chéo của HPR ≤ 0,00, MPR đạt 0,51 (SVM). Với dự báo MPR ngày hôm sau, việc lặp lại giá trị hôm nay (persistence) được kiểm định chọn. Thêm HPR thượng nguồn vào các biến giai đoạn 2 làm sai số kiểm tra giảm 40 %, và thấp hơn persistence 18 %. Thêm tín hiệu quá trình giai đoạn 1 làm dự báo tệ hơn nhiều, vì giai đoạn kiểm tra là một chế độ vận hành mới.

Kết hợp với phân tích thiết kế cảm biến, các kết quả cùng chỉ tới tải hữu cơ chuyển giữa hai bể là đại lượng then chốt chưa được đo. Thiết bị phân tích COD/đường online giữa hai bể là cảm biến cần tích hợp đầu tiên.

## Tóm tắt kết quả

| Câu hỏi | Trả lời trên dữ liệu hiện có | Mục |
|---|---|---|
| Biến nào mô tả mỗi giai đoạn? | Tập Combined: 9 biến (S1 PTN), 10 (S2 PTN), 8 (S1 pilot), 8 (S2 pilot). Gồm thành phần khí, pH, ORP, phần trăm loại bỏ đường và COD, và thay đổi theo ngày. | [§2.2](#22-tập-đầu-vào-combined) |
| Biến nào quan trọng nhất (xếp hạng đặc trưng)? | **S1 PTN → HPR:** hàm lượng H₂, sugar removal, hàm lượng CO₂, COD removal. **S2 PTN → MPR:** ORP, COD removal. **S1 pilot:** COD removal, pH. **S2 pilot:** pH. | [§4.1](#41-xếp-hạng-đặc-trưng) |
| GRA và SHAP có nhất quán không? | Chỉ một phần (Spearman ρ giữa hai thứ hạng: 0,40; −0,13; −0,02; 0,17). GRA không phân biệt dấu và xếp ORP, CO₂ (tương quan âm mạnh) cuối cùng. Quyết định dựa trên SHAP và thống kê có dấu. | [§4.1.5](#415-mức-độ-đồng-thuận-giữa-các-phương-pháp-xếp-hạng) |
| Mô hình học máy nào tốt nhất? | S1 PTN: RF (CV R² 0,69), XGBoost tốt nhất theo thời gian (0,41). S2 PTN: KNN (0,79), RF tốt nhất theo thời gian (0,53). Các mô hình tổ hợp cây ổn định nhất qua các cách kiểm định. | [§4.2](#42-mô-hình-học-máy) |
| Cần bao nhiêu biến? | 4 biến đầu theo GRA cho R² kiểm tra 0,77–0,85 ở S1 PTN; 7 biến cho 0,84 ở S2 PTN. Đây là kết quả mô tả, vì cùng các dòng kiểm tra được dùng cho mọi tiền tố. | [§4.2.3](#423-số-lượng-biến-quét-tiền-tố-gra) |
| Giá trị thay đổi theo ngày (Δ) có giúp không? | Không. Biến mức cho R² 0,74 / 0,80; biến Δ một mình ≈ 0; cả hai cùng nhau 0,70 / 0,79. | [§4.3](#43-biến-mức-và-biến-thay-đổi-theo-ngày) |
| Có dự báo được MPR ngày hôm sau không? | Persistence được kiểm định chọn (MSE kiểm tra 0,0181). Giai đoạn 2 + HPR thượng nguồn cho MSE 0,0148 (R² 0,12). Tín hiệu quá trình giai đoạn 1 thất bại (MSE 0,15) khi chế độ vận hành thay đổi. | [§4.4](#44-chuỗi-thời-gian-dự-báo-metan-ngày-hôm-sau) |
| Cảm biến nào trước? | Thiết bị phân tích COD/đường online giữa hai bể, ưu tiên 1 ở cả hai quy mô. Các đầu dò pH và ORP hiện có nên được ghi liên tục. | [§4.5](#45-thiết-kế-cảm-biến) |

**Phạm vi.** Mỗi quy mô chỉ có một lần chạy, và mỗi thay đổi vận hành chỉ xảy ra một lần, lẫn với thời gian. Các thứ hạng và mô hình mô tả các lần chạy này. Chúng là **giả thuyết cho thí nghiệm tiếp theo, không phải hiệu ứng nhân quả hay điểm vận hành đã kiểm chứng** ([§7](#7-hạn-chế)).

---

# 1. Giới thiệu

Trong quá trình hai giai đoạn, giai đoạn 1 (sinh axit, pH ≈ 5,5–6) chuyển đường thành H₂, CO₂ và axit béo bay hơi, còn giai đoạn 2 (sinh metan, pH ≈ 7,3) chuyển dòng ra của giai đoạn 1 thành CH₄. Người vận hành đọc được online thành phần khí, pH và ORP. Tuy nhiên, tải hữu cơ (COD và đường) lại đến từ phân tích phòng thí nghiệm, làm hai ngày một lần hoặc thưa hơn. Nghiên cứu trả lời bốn câu hỏi:

- **Q1 (xếp hạng đặc trưng).** Biến đã ghi nào giải thích HPR và MPR, và các phương pháp xếp hạng nhất quán đến mức nào?
- **Q2 (học máy).** Năm mô hình hồi quy chuẩn ước lượng sản lượng cùng ngày tốt đến đâu, và cần bao nhiêu biến?
- **Q3 (chuỗi thời gian).** Thông tin giai đoạn 1 có cải thiện dự báo MPR giai đoạn 2 ngày hôm sau không?
- **Q4 (quá trình).** Q1–Q3 có ý nghĩa gì cho việc giám sát và vận hành, và nên thêm cảm biến nào trước?

Quy trình theo Wang và cộng sự, *Int. J. Hydrogen Energy* 68 (2024) 388–397 (GRA → SHAP → năm mô hình trên các tiền tố GRA). Nghiên cứu bổ sung kiểm định chéo, phân tích mức so với thay đổi, dự báo nhân quả và bước thiết kế cảm biến.

# 2. Dữ liệu

## 2.1 Các lần chạy thí nghiệm

Tệp `Data/Data-v2.xlsx` có một trang cho mỗi quy mô và giai đoạn.

| Quy mô | Bể phản ứng | Lần chạy được phân tích | Số ngày mỗi giai đoạn sau tiền xử lý | Ngày có phân tích COD/đường | Chia ngẫu nhiên (seed 42) |
|---|---|---|---:|---:|---|
| PTN | 2 L + 2 L | ngày 0–80 | 79 | 35 | 63 huấn luyện / 16 kiểm tra |
| Pilot | 60 L + 550 L | lần chạy chính thức, ngày 0–28; bỏ lần khởi động hỏng 5 ngày | 29 | 15 | 23 huấn luyện / 6 kiểm tra |

Biến mục tiêu là HPR (giai đoạn 1) và MPR (giai đoạn 2), tính bằng L khí trên L bể mỗi ngày (L/L/d). Trang giai đoạn 1 của pilot ghi cột khí là `CH4 conetnt` / `Methane production rate`, nhưng thực chất chứa tỷ lệ H₂ và HPR. Bộ đọc dữ liệu đổi tên tiêu đề và giữ nguyên giá trị.

**Các giai đoạn vận hành ở PTN** (theo ghi chú trong tệp):

| Ngày | Điều kiện |
|---|---|
| 0–12 | khởi động |
| 13–19 | HRT giai đoạn 2 là 144 h |
| 20–36 | 20 % rỉ đường |
| 37–50 | 40 % rỉ đường |
| 51–65 | 60 % rỉ đường, pH S1 ≈ 6 |
| 66–68 | sự cố đường cấp liệu |
| 69–80 | 60 % rỉ đường, pH S1 5,5 |

## 2.2 Tập đầu vào Combined

**Định nghĩa.** Hàng 1 của mỗi trang đánh dấu các cột là biến đầu vào và một cột sản lượng (Label). Combined lấy **mọi cột đầu vào được đánh dấu**. Sau đó bỏ cột nào là mã hóa lại chính xác của cột khác (|r| > 0,999 trên các ngày cả hai đều có giá trị) và giữ phép đo trực tiếp. Ở mọi trang, việc này bỏ cùng ba cột:

- residual sugar %, bằng 100 − sugar removal %;
- residual COD %, bằng 100 − COD removal %;
- ΔpH2_normalization, bằng pH trừ một giá trị tham chiếu cố định, nhân 100.

Các cột bị bỏ được ghi trong `.analysis/feature_groups/<scale>/<stage>/Combined/analysis.json`.

**Loại biến.**

- Biến **mức (Level)** là giá trị trong ngày.
- Biến **thay đổi theo ngày (Δ)** là hôm nay trừ hôm qua, do người vận hành tính trong tệp; ΔpH1 được nhân 100 ở ba trong bốn trang.

**Nguồn đo.** Tỷ lệ khí đến từ thiết bị phân tích khí, pH và ORP từ đầu dò trong bể (đều online, đọc mỗi ngày một lần). Phần trăm loại bỏ đến từ phân tích PTN đầu vào và đầu ra: loại bỏ = 100 × (vào − ra) / vào.

Dưới đây liệt kê mọi biến của từng trang. "Ngày đo / nội suy" đếm số ngày giữ lại mà giá trị được ghi thật hoặc được điền bằng nội suy (§2.3). Trung bình ± độ lệch chuẩn và khoảng giá trị tính trên các ngày giữ lại. Bảng đầy đủ: `combined_features.csv` trong mỗi thư mục `Combined/`, ví dụ [giai đoạn 1 PTN](results/feature_groups/lab_scale/1st_stage/Combined/combined_features.csv).

**Bảng 1a. S1 PTN (bể H₂) → HPR: 9 biến**

| Cột | Biến | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Mức | % | Thiết bị phân tích khí (online) | 79 / 0 | 36,6 ± 9,9 | 16,9 đến 55,8 |
| E | ΔH₂ content | Δ | % | Thiết bị phân tích khí (online) | 79 / 0 | −0,41 ± 3,75 | −14,63 đến 11,71 |
| H | CO₂ content | Mức | % | Thiết bị phân tích khí (online) | 79 / 0 | 50,9 ± 8,9 | 32,3 đến 69,8 |
| I | ΔCO₂ content | Δ | % | Thiết bị phân tích khí (online) | 79 / 0 | 0,2 ± 6,7 | −14,8 đến 30,1 |
| K | pH | Mức | – | Đầu dò pH (online) | 79 / 0 | 5,89 ± 0,21 | 5,41 đến 6,36 |
| M | ΔpH1 | Δ | đơn vị pH × 100 | Đầu dò pH (online) | 79 / 0 | −0,7 ± 16,5 | −62,0 đến 73,0 |
| Q | ΔORP | Δ | mV | Đầu dò ORP (online) | 79 / 0 | 0,0 ± 15,2 | −51,0 đến 30,0 |
| W | Sugar removal | Mức | % | Phân tích PTN đường vào và ra | 35 / 44 | 91,9 ± 6,1 | 75,1 đến 98,2 |
| AA | COD removal | Mức | % | Phân tích PTN COD vào và ra | 35 / 44 | 11,5 ± 4,9 | 2,3 đến 21,4 |

HPR trên 79 ngày giữ lại: 6,24 ± 3,22 L/L/d (0,52–14,55). ORP mức của giai đoạn 1 không được đánh dấu là đầu vào ở trang này, chỉ có thay đổi theo ngày của nó.

**Bảng 1b. S2 PTN (bể CH₄) → MPR: 10 biến**

| Cột | Biến | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Mức | % | Thiết bị phân tích khí (online) | 79 / 0 | 0,92 ± 0,19 | 0,89 đến 2,63 |
| E | ΔH₂ content | Δ | % | Thiết bị phân tích khí (online) | 76 / 3 | 0,00 ± 0,27 | −1,71 đến 1,67 |
| G | CH₄ content | Mức | % | Thiết bị phân tích khí (online) | 79 / 0 | 64,1 ± 4,4 | 44,8 đến 72,8 |
| H | ΔCH₄ content | Δ | % | Thiết bị phân tích khí (online) | 79 / 0 | 0,0 ± 5,0 | −21,0 đến 24,7 |
| O | pH | Mức | – | Đầu dò pH (online) | 79 / 0 | 7,33 ± 0,22 | 6,35 đến 7,62 |
| Q | ΔpH1 | Δ | đơn vị pH × 100 | Đầu dò pH (online) | 79 / 0 | 0,3 ± 13,0 | −59,0 đến 54,0 |
| T | ORP | Mức | mV | Đầu dò ORP (online) | 79 / 0 | −517,6 ± 20,2 | −540,0 đến −439,0 |
| U | ΔORP | Δ | mV | Đầu dò ORP (online) | 79 / 0 | −0,4 ± 7,7 | −35,0 đến 40,0 |
| AA | Sugar removal | Mức | % | Phân tích PTN đường vào và ra | 35 / 44 | 80,0 ± 8,3 | 52,4 đến 94,1 |
| AE | COD removal | Mức | % | Phân tích PTN COD vào và ra | 35 / 44 | 58,8 ± 19,2 | 14,8 đến 89,4 |

MPR: 0,81 ± 0,32 L/L/d (0,07–1,44).

**Bảng 1c. S1 pilot → HPR: 8 biến**

| Cột | Biến | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Mức | % | Thiết bị phân tích khí (online) | 29 / 0 | 38,3 ± 5,3 | 31,6 đến 52,4 |
| E | ΔH₂ content | Δ | % | Thiết bị phân tích khí (online) | 29 / 0 | −0,60 ± 2,91 | −9,30 đến 4,90 |
| H | pH | Mức | – | Đầu dò pH (online) | 29 / 0 | 6,19 ± 0,19 | 5,76 đến 6,55 |
| J | ΔpH1 | Δ | đơn vị pH × 100 | Đầu dò pH (online) | 29 / 0 | −17,3 ± 91,2 | −481,0 đến 43,0 |
| M | ORP | Mức | mV | Đầu dò ORP (online) | 29 / 0 | −466,4 ± 79,6 | −544,0 đến −98,0 |
| N | ΔORP | Δ | mV | Đầu dò ORP (online) | 29 / 0 | 5,3 ± 109,0 | −402,0 đến 400,0 |
| T | Sugar removal | Mức | % | Phân tích PTN đường vào và ra | 15 / 14 | 88,4 ± 3,9 | 71,5 đến 91,4 |
| X | COD removal | Mức | % | Phân tích PTN COD vào và ra | 15 / 14 | 17,8 ± 3,0 | 12,8 đến 23,0 |

HPR: 3,64 ± 1,40 L/L/d (0,72–6,34).

**Bảng 1d. S2 pilot → MPR: 8 biến**

| Cột | Biến | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | CH₄ content | Mức | % | Thiết bị phân tích khí (online) | 29 / 0 | 50,3 ± 6,2 | 30,0 đến 59,7 |
| E | ΔCH₄ content | Δ | % | Thiết bị phân tích khí (online) | 29 / 0 | 0,04 ± 4,97 | −20,97 đến 9,40 |
| H | pH | Mức | – | Đầu dò pH (online) | 29 / 0 | 7,08 ± 0,28 | 6,30 đến 7,34 |
| I | ΔpH1 | Δ | đơn vị pH | Đầu dò pH (online) | 29 / 0 | 0,03 ± 0,11 | −0,38 đến 0,24 |
| K | ORP | Mức | mV | Đầu dò ORP (online) | 29 / 0 | −494,0 ± 14,3 | −522,0 đến −458,0 |
| L | ΔORP | Δ | mV | Đầu dò ORP (online) | 29 / 0 | −3,7 ± 21,3 | −94,0 đến 26,0 |
| R | Sugar removal | Mức | % | Phân tích PTN đường vào và ra | 15 / 14 | 44,4 ± 13,7 | 22,7 đến 77,4 |
| V | COD removal | Mức | % | Phân tích PTN COD vào và ra | 15 / 14 | 24,1 ± 10,6 | 5,1 đến 41,5 |

MPR: 0,57 ± 0,24 L/L/d (0,11–0,87).

**Nhận xét về các biến.**

- Giai đoạn 1 là sinh axit ở cả hai quy mô: pH 5,9–6,2, tỷ lệ H₂ 37–38 %, sugar removal ≈ 90 %. COD removal của nó thấp (12–18 %) vì đường được chuyển thành axit béo hòa tan chứ không bị loại khỏi dòng.
- Giai đoạn 2 loại phần lớn COD còn lại ở PTN (59 %) nhưng ít ở pilot (24 %). Vi sinh pilot mới 29 ngày tuổi.
- Ở PTN, 44/79 giá trị phân tích mỗi giai đoạn là nội suy; ở pilot là 14/29 (§2.3). Khí, pH và ORP được đo mỗi ngày.

## 2.3 Tiền xử lý và dữ liệu thiếu

Mọi giá trị đã ghi được dùng nguyên trạng. Ghi chú vận hành như `排氣管線未接，數據缺失` (ngày 58, PTN) không làm thay đổi hay loại bỏ giá trị nào. Ô trống được điền như bài báo mẫu (Wang và cộng sự, 2024, §2.1):

- **Phương pháp:** `interpolate()` tuyến tính của pandas theo thời gian nuôi, trong từng lần chạy. Các lần chạy không bao giờ được nối với nhau.
- **Biến đầu vào:** điền theo chiều thuận mặc định của pandas. Việc này chủ yếu ảnh hưởng tới các chỉ tiêu phân tích PTN.
- **Sản lượng:** chỉ điền giữa hai ngày có đo, không ngoại suy. Không có giá trị sản lượng nào bị thiếu.
- **Bị loại:** các dòng vẫn thiếu sau khi điền, tức ngày 0–1 ở PTN, trước lần phân tích đầu tiên.

Mã: [hydrogen_gra/preprocessing.py](hydrogen_gra/preprocessing.py).

# 3. Phương pháp

## 3.1 Xếp hạng đặc trưng

1. **Phân tích quan hệ xám (GRA Deng).** Mỗi biến và mục tiêu được chuẩn hóa min–max rồi chia cho trung bình. Hệ số quan hệ xám dùng ξ = 0,5, và cấp quan hệ là trung bình các hệ số. GRA được tính **chỉ trên các dòng huấn luyện**, vì thứ tự của nó quyết định tiền tố biến nào được chấm điểm trên dòng kiểm tra. Để kiểm tra độ nhạy, GRA chỉ với min–max cũng được tính (`gra_sensitivity.csv`).
2. **SHAP.** Một Random Forest (100 cây, seed 42) được khớp trên 80 % dòng huấn luyện với mọi biến Combined. Giá trị TreeSHAP được đổi về L/L/d, và việc chúng tái tạo đúng dự đoán được kiểm tra (sai số < 10⁻⁶). Mức quan trọng là trung bình |SHAP| trên mọi ngày giữ lại, kèm tỷ lệ phần trăm của tổng.
3. **Tương quan.** Pearson r và Spearman ρ của từng biến với sản lượng cho biết chiều của quan hệ, điều mà GRA không cho.
4. **Xếp hạng tín hiệu cảm biến (§4.5).** Xếp hạng này dùng tín hiệu vật lý, kể cả tín hiệu không được đánh dấu như COD vào/ra và ORP mức của giai đoạn 1. Nó lấy trung bình **GRA đã căn chỉnh dấu** (tín hiệu tương quan âm được lật trước) với SHAP thành "tỷ lệ quan trọng %".

## 3.2 Mô hình học máy

Năm mô hình hồi quy được dùng như bài báo mẫu. Biến đầu vào và mục tiêu được chuẩn hóa MinMax, với bộ chuẩn hóa chỉ khớp trên dòng huấn luyện.

| Mô hình | Thiết lập |
|---|---|
| SVM | `SVR` của scikit-learn, nhân RBF, C = 1, ε = 0,1 mặc định |
| DT | `DecisionTreeRegressor`, không tỉa, seed 42 |
| RF | `RandomForestRegressor`, 100 cây, seed 42 |
| XGBoost | `XGBRegressor`, 100 cây, độ sâu 6, tốc độ học 0,3 |
| KNN | `KNeighborsRegressor`, k = 5, trọng số đều |

**Các cách kiểm định.**

- **Chia theo bài báo:** chia ngẫu nhiên 80/20 (seed 42). Mô hình được khớp trên *k* biến đầu theo GRA, với *k* = 1 … tất cả, và chấm bằng R², MSE, RMSE, MAE trên cùng các dòng kiểm tra.
- **CV xáo trộn lặp lại:** 10 × 5-fold, với mọi biến Combined và bộ chuẩn hóa khớp trong từng fold. R² trung bình là điểm chính để so sánh mô hình.
- **CV theo thời gian:** 5 khối ngày liên tiếp. Mỗi khối được dự đoán từ các khối còn lại, nên một ngày phân tích nội suy không thể được dự đoán từ chính các ngày lân cận của nó. Đây là ước lượng chặt hơn cho một giai đoạn mới của lần chạy.

## 3.3 Biến mức và biến thay đổi theo ngày

Combined được tách thành biến Mức và biến Δ. Mỗi tập (Mức, Δ, Mức + Δ) được chấm với năm mô hình bằng 5 × 5-fold và CV theo thời gian, cho hai mục tiêu:

- sản lượng cùng ngày;
- thay đổi sản lượng theo ngày.

Một biến thể bỏ hàm lượng chính khí được sinh ra (H₂ cho giai đoạn 1, CH₄ cho giai đoạn 2) để loại phần quan hệ đến từ công thức sản lượng (sản lượng = lưu lượng khí × tỷ lệ khí).

## 3.4 Dự báo chuỗi thời gian (PTN)

**Nhiệm vụ.** Cuối ngày *t*, dự báo MPR giai đoạn 2 ngày *t* + 1. Chỉ dùng dữ liệu có sẵn tới ngày *t*: chỉ tiêu phân tích được mang tiếp từ lần đo gần nhất chứ không nội suy, và mỗi chỉ tiêu có thêm biến "tuổi" (số ngày từ lần đo). Lần chạy pilot (29 ngày) quá ngắn.

**Mẫu.** 75 ngày quyết định được chia theo thời gian:

- **phát triển:** 60 ngày (ngày mục tiêu 6–65);
- **kiểm tra:** 15 ngày giữ nguyên (66–80).

**Các cấu hình đầu vào.**

| Cấu hình | Biến đầu vào |
|---|---|
| Persistence | MPR(*t* + 1) = MPR(*t*) |
| Lịch sử MPR | MPR tại *t*, *t* − 1, … |
| Giai đoạn 2 | lịch sử MPR + các biến Combined giai đoạn 2 |
| + HPR | Giai đoạn 2 + HPR thượng nguồn, trễ 0–3 ngày |
| + Quá trình | Giai đoạn 2 + biến Combined giai đoạn 1 và COD/đường đầu ra giai đoạn 1, trễ 0–3 ngày |
| + Cả hai | Giai đoạn 2 + HPR + biến quá trình giai đoạn 1 |
| S1 + S2 chọn lọc | *k* tín hiệu đầu (*k* = 1–8) theo tỷ lệ quan trọng có xét độ trễ, tính trong các fold huấn luyện |

**Mô hình.**

- Ridge (α = 10);
- RF (80 cây, độ sâu 3);
- XGBoost (60 cây, độ sâu 2, λ = 5).

**Tìm kiếm và lựa chọn.** Lịch sử 1–3 ngày và độ trễ thượng nguồn 0–3 ngày, tổng cộng 414 ứng viên. Kiểm định tiến (cửa sổ mở rộng, 3 fold, cách 1 ngày, 45 ngày kiểm định). Ứng viên có MSE kiểm định thấp nhất được chọn và chấm một lần trên các ngày kiểm tra.

**Độ bất định.** Lợi ích so với cấu hình giai đoạn 2 có khoảng tin cậy bootstrap khối 3 ngày (1000 lần). Tự tương quan phần dư được kiểm tra.

## 3.5 Thiết kế cảm biến

Tín hiệu vật lý được gán vào cảm biến. Bốn phân tích tiếp theo:

- **A.** Soft sensor thay từng chỉ tiêu COD/đường bằng tín hiệu online, kiểm tra bỏ-một-giai-đoạn và theo thời gian, so với việc mang tiếp giá trị phân tích gần nhất.
- **B.** Liên hệ Spearman toàn lần chạy và trong từng giai đoạn, với khoảng bootstrap khối 3 ngày.
- **C.** Sản lượng theo giai đoạn vận hành.
- **D.** Tỷ lệ quan trọng GRA + SHAP và thứ tự ưu tiên cảm biến.

---

# 4. Kết quả

## 4.1 Xếp hạng đặc trưng

### 4.1.1 S1 PTN → HPR

**Bảng 2a.** Xếp hạng các biến Combined, sắp theo SHAP. Cấp GRA trên dòng huấn luyện. Pearson r và Spearman ρ trên 79 ngày giữ lại.

| Biến | Cấp GRA (hạng) | Hạng GRA min–max | \|SHAP\| TB L/L/d (tỷ lệ) | Hạng SHAP | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| H₂ content | 0,885 (1) | 1 | 1,82 (61 %) | 1 | 0,79 | 0,78 |
| Sugar removal | 0,828 (3) | 9 | 0,621 (21 %) | 2 | 0,46 | 0,25 |
| CO₂ content | 0,678 (9) | 8 | 0,236 (8 %) | 3 | −0,55 | −0,57 |
| COD removal | 0,818 (4) | 3 | 0,150 (5 %) | 4 | 0,65 | 0,56 |
| ΔORP | 0,759 (7) | 7 | 0,063 (2 %) | 5 | −0,05 | −0,05 |
| ΔH₂ content | 0,780 (5) | 4 | 0,032 (1 %) | 6 | 0,10 | 0,15 |
| pH | 0,836 (2) | 2 | 0,026 (1 %) | 7 | 0,55 | 0,40 |
| ΔpH1 | 0,775 (6) | 6 | 0,024 (1 %) | 8 | 0,09 | 0,01 |
| ΔCO₂ content | 0,742 (8) | 5 | 0,015 (1 %) | 9 | −0,08 | −0,02 |

![GRA và SHAP, S1 PTN](results/feature_groups/lab_scale/1st_stage/Combined/gra_vs_shap.png)

![SHAP beeswarm, S1 PTN](results/feature_groups/lab_scale/1st_stage/Combined/shap_beeswarm.png)

**Diễn giải.**

- **Hàm lượng H₂** chiếm 61 % mức quan trọng, và tỷ lệ H₂ cao hơn làm HPR dự đoán cao hơn (r = 0,79). Điều này một phần là tất yếu: HPR = lưu lượng biogas × tỷ lệ H₂ ÷ thể tích. Nó xác nhận tỷ lệ H₂ là chỉ báo online trực tiếp nhất của sản lượng hydro, nhưng không phải nguyên nhân độc lập.
- **Sugar removal** đứng thứ hai (21 %). Ngày chuyển hóa đường triệt để hơn cho nhiều H₂ hơn, tức mối liên hệ sử dụng cơ chất của lên men tối.
- **Hàm lượng CO₂** đứng thứ ba và có dấu âm (r = −0,55). Với thành phần khí cố định, nhiều CO₂ nghĩa là ít H₂, và tỷ lệ CO₂ cao cho thấy các con đường tiêu thụ H₂ hoặc không sinh H₂.
- **COD removal** đứng thứ tư (r = 0,65).
- **pH** tương quan với HPR (r = 0,55) nhưng đóng góp ít khi đã biết các biến khí và phân tích (1 %). Thông tin của nó trùng với các biến đó.
- Tất cả biến Δ cộng lại chiếm khoảng 5 % mức quan trọng.

### 4.1.2 S2 PTN → MPR

**Bảng 2b.**

| Biến | Cấp GRA (hạng) | Hạng GRA min–max | \|SHAP\| TB L/L/d (tỷ lệ) | Hạng SHAP | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| ORP | 0,955 (10) | 9 | 0,224 (60 %) | 1 | −0,75 | −0,80 |
| COD removal | 0,992 (1) | 1 | 0,085 (23 %) | 2 | 0,85 | 0,83 |
| ΔORP | 0,984 (6) | 7 | 0,020 (5 %) | 3 | 0,11 | 0,00 |
| H₂ content | 0,957 (9) | 10 | 0,009 (2 %) | 4 | 0,00 | −0,26 |
| pH | 0,989 (2) | 8 | 0,007 (2 %) | 5 | 0,65 | 0,71 |
| CH₄ content | 0,981 (7) | 3 | 0,006 (2 %) | 6 | −0,23 | −0,24 |
| ΔCH₄ content | 0,984 (4) | 6 | 0,006 (2 %) | 7 | −0,02 | 0,05 |
| ΔH₂ content | 0,984 (3) | 4 | 0,006 (2 %) | 8 | 0,09 | 0,05 |
| Sugar removal | 0,980 (8) | 5 | 0,004 (1 %) | 9 | −0,15 | −0,08 |
| ΔpH1 | 0,984 (5) | 2 | 0,004 (1 %) | 10 | −0,12 | 0,05 |

![GRA và SHAP, S2 PTN](results/feature_groups/lab_scale/2nd_stage/Combined/gra_vs_shap.png)

![SHAP beeswarm, S2 PTN](results/feature_groups/lab_scale/2nd_stage/Combined/shap_beeswarm.png)

**Diễn giải.**

- **ORP** (60 %) và **COD removal** (23 %) chiếm 83 % mức quan trọng.
- ORP càng âm, CH₄ càng nhiều (r = −0,75). Vi khuẩn sinh metan cần môi trường khử mạnh (ở đây ORP < −500 mV).
- COD removal càng cao, CH₄ càng nhiều (r = 0,85): phần COD mà giai đoạn 2 loại bỏ chính là phần được chuyển thành metan.
- **pH** có tương quan (r = 0,65) nhưng đóng góp ít khi đã có ORP và COD removal.
- Bản thân tỷ lệ CH₄ hầu như không quan trọng (2 %): MPR thay đổi chủ yếu theo lưu lượng biogas, không theo thành phần.

### 4.1.3 S1 pilot → HPR

**Bảng 2c.**

| Biến | Cấp GRA (hạng) | Hạng GRA min–max | \|SHAP\| TB L/L/d (tỷ lệ) | Hạng SHAP | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| COD removal | 0,748 (6) | 3 | 0,373 (33 %) | 1 | 0,48 | 0,48 |
| pH | 0,790 (3) | 1 | 0,300 (26 %) | 2 | 0,37 | 0,55 |
| Sugar removal | 0,802 (2) | 4 | 0,152 (13 %) | 3 | 0,35 | 0,22 |
| ΔH₂ content | 0,759 (5) | 2 | 0,112 (10 %) | 4 | 0,03 | −0,02 |
| H₂ content | 0,728 (7) | 6 | 0,095 (8 %) | 5 | 0,12 | 0,41 |
| ΔORP | 0,775 (4) | 5 | 0,054 (5 %) | 6 | −0,07 | 0,08 |
| ORP | 0,684 (8) | 8 | 0,035 (3 %) | 7 | −0,12 | −0,19 |
| ΔpH1 | 0,812 (1) | 7 | 0,025 (2 %) | 8 | 0,41 | 0,22 |

Ở pilot, các tín hiệu tải hữu cơ (COD và sugar removal, cộng lại 46 %) và pH (26 %) dẫn đầu. Tỷ lệ H₂ ít quan trọng hơn nhiều so với PTN. HPR đo được ở pilot còn bị ảnh hưởng bởi rò nắp (ngày 1–11), làm thay đổi lưu lượng khí mà không đổi thành phần. Xếp hạng này dựa trên một mô hình không tổng quát hóa được (§4.2), nên chỉ mang tính tham khảo.

### 4.1.4 S2 pilot → MPR

**Bảng 2d.**

| Biến | Cấp GRA (hạng) | Hạng GRA min–max | \|SHAP\| TB L/L/d (tỷ lệ) | Hạng SHAP | Pearson r | Spearman ρ |
|---|---:|---:|---:|---:|---:|---:|
| pH | 0,822 (1) | 1 | 0,193 (71 %) | 1 | 0,76 | 0,76 |
| ΔCH₄ content | 0,715 (6) | 5 | 0,018 (7 %) | 2 | 0,12 | −0,07 |
| ΔORP | 0,736 (5) | 4 | 0,016 (6 %) | 3 | 0,31 | 0,19 |
| ORP | 0,657 (8) | 8 | 0,014 (5 %) | 4 | −0,29 | −0,10 |
| Sugar removal | 0,759 (4) | 6 | 0,010 (4 %) | 5 | 0,32 | 0,39 |
| COD removal | 0,787 (2) | 3 | 0,009 (3 %) | 6 | 0,60 | 0,58 |
| CH₄ content | 0,782 (3) | 2 | 0,006 (2 %) | 7 | 0,57 | 0,42 |
| ΔpH1 | 0,694 (7) | 7 | 0,005 (2 %) | 8 | −0,09 | −0,18 |

Trong bể sinh metan pilot còn non, **pH** chi phối (71 %, r = 0,76): MPR tăng khi độ đệm và pH của bể hồi phục trong giai đoạn khởi động. GRA và SHAP đồng ý ở hạng nhất.

### 4.1.5 Mức độ đồng thuận giữa các phương pháp xếp hạng

| Trang | Spearman ρ, hạng GRA so với hạng SHAP | Spearman ρ, GRA (min–max + TB) so với GRA (min–max) | Biến GRA xếp cuối dù \|r\| > 0,5 |
|---|---:|---:|---|
| S1 PTN | 0,40 | 0,60 | CO₂ content (r = −0,55) |
| S2 PTN | −0,13 | 0,53 | ORP (r = −0,75) |
| S1 pilot | −0,02 | 0,24 | — |
| S2 pilot | 0,17 | 0,90 | — |

Hai tính chất của GRA Deng giải thích sự bất đồng:

1. **GRA không phân biệt dấu.** Quan hệ âm mạnh bị coi là không giống nhau. Hai tín hiệu âm rõ nhất, CO₂ ở giai đoạn 1 và ORP ở giai đoạn 2, bị GRA xếp cuối, dù SHAP và tương quan xếp chúng trong top 3.
2. **Chia cho trung bình làm nén các cấp.** Ở S2 PTN, cả mười cấp nằm giữa 0,955 và 0,992, nên thứ tự GRA ở đó gần như tùy ý. Biến thể chỉ min–max sắp xếp lại (đồng thuận hạng 0,53).

**Hệ quả.** Không nên dùng riêng GRA để quyết định giữ biến nào. Xếp hạng thiết kế cảm biến (§4.5.4) vì vậy dùng GRA đã căn chỉnh dấu lấy trung bình với SHAP, và kết luận dựa trên các biến mà SHAP và tương quan cùng đồng ý.

## 4.2 Mô hình học máy

### 4.2.1 Phép chia kiểm tra ngẫu nhiên theo bài báo (mọi biến Combined)

**Bảng 3.** Chỉ số trên tập kiểm tra với mọi biến Combined (16 ngày PTN / 6 ngày pilot; `all_feature_model_metrics.csv`). Đơn vị L/L/d; MSE tính bằng (L/L/d)².

| Trang | Mô hình | R² | MSE | RMSE | MAE |
|---|---|---:|---:|---:|---:|
| S1 PTN (HPR) | SVM | 0,59 | 5,78 | 2,40 | 1,85 |
| | DT | **0,81** | **2,76** | 1,66 | 1,24 |
| | RF | 0,77 | 3,33 | 1,83 | **1,13** |
| | XGBoost | 0,80 | 2,84 | 1,69 | 1,16 |
| | KNN | 0,70 | 4,25 | 2,06 | 1,43 |
| S2 PTN (MPR) | SVM | 0,71 | 0,0203 | 0,143 | 0,124 |
| | DT | 0,60 | 0,0281 | 0,168 | 0,129 |
| | RF | 0,66 | 0,0236 | 0,154 | 0,120 |
| | XGBoost | 0,50 | 0,0351 | 0,187 | 0,139 |
| | KNN | **0,82** | **0,0125** | **0,112** | **0,089** |
| S1 pilot (HPR) | SVM / DT / RF / XGBoost / KNN | 0,32 / −0,10 / 0,59 / 0,35 / 0,59 | 0,89 / 1,43 / 0,54 / 0,84 / 0,53 | | |
| S2 pilot (MPR) | SVM / DT / RF / XGBoost / KNN | 0,25 / −1,58 / −3,05 / −5,37 / 0,02 | 0,014 / 0,047 / 0,074 / 0,116 / 0,018 | | |

![Dự đoán và đo, S2 PTN, KNN](results/feature_groups/lab_scale/2nd_stage/Combined/KNN_predicted_vs_measured.png)

![Dự đoán và đo, S1 PTN, XGBoost](results/feature_groups/lab_scale/1st_stage/Combined/XGBoost_predicted_vs_measured.png)

![R² của năm mô hình, S1 PTN](results/feature_groups/lab_scale/1st_stage/Combined/r2_model_comparison.png)

Một phép chia ngẫu nhiên 16 ngày xếp hạng mô hình khác với kiểm định chéo (ở đây DT tốt nhất, nhưng kém nhất khi CV). Với 6 ngày kiểm tra ở pilot, R² dao động từ −5,4 đến 0,59 giữa các mô hình, nên **một phép chia pilot đơn lẻ không thể diễn giải**.

### 4.2.2 Kiểm định chéo (mọi biến Combined)

**Bảng 4.** `cross_validation.csv` trong mỗi thư mục giai đoạn. CV xáo trộn là trung bình ± ĐLC của 10 × 5-fold; CV theo thời gian là một lượt 5-fold trên các khối liên tiếp.

| Trang | Mô hình | R² CV xáo trộn | MSE CV xáo trộn | R² CV theo thời gian | MSE CV theo thời gian |
|---|---|---:|---:|---:|---:|
| S1 PTN (HPR) | SVM | 0,63 ± 0,03 | 3,79 | 0,05 | 9,76 |
| | DT | 0,58 ± 0,13 | 4,28 | 0,25 | 7,72 |
| | RF | **0,69 ± 0,04** | **3,13** | 0,30 | 7,13 |
| | XGBoost | 0,69 ± 0,06 | 3,23 | **0,41** | **6,01** |
| | KNN | 0,63 ± 0,04 | 3,84 | 0,00 | 10,24 |
| S2 PTN (MPR) | SVM | 0,75 ± 0,01 | 0,0254 | 0,33 | 0,0690 |
| | DT | 0,66 ± 0,05 | 0,0348 | 0,09 | 0,0936 |
| | RF | 0,79 ± 0,02 | 0,0221 | **0,53** | **0,0484** |
| | XGBoost | 0,77 ± 0,02 | 0,0241 | 0,32 | 0,0700 |
| | KNN | **0,79 ± 0,02** | **0,0212** | 0,47 | 0,0544 |
| S1 pilot (HPR) | SVM | −0,10 ± 0,15 | 2,09 | −0,49 | 2,82 |
| | DT | −0,84 ± 0,31 | 3,49 | −0,82 | 3,46 |
| | RF | −0,07 ± 0,12 | 2,03 | −0,19 | 2,26 |
| | XGBoost | −0,57 ± 0,24 | 2,97 | −0,73 | 3,28 |
| | KNN | 0,00 ± 0,11 | 1,89 | −0,25 | 2,38 |
| S2 pilot (MPR) | SVM | **0,51 ± 0,06** | 0,0265 | −0,03 | 0,0558 |
| | DT | −0,01 ± 0,24 | 0,0548 | −0,72 | 0,0931 |
| | RF | 0,32 ± 0,10 | 0,0368 | **0,22** | **0,0420** |
| | XGBoost | 0,04 ± 0,13 | 0,0516 | −0,12 | 0,0606 |
| | KNN | 0,18 ± 0,12 | 0,0442 | −0,24 | 0,0671 |

![R² kiểm định chéo, S1 PTN](results/feature_groups/lab_scale/1st_stage/cross_validation.png)

![R² kiểm định chéo, S2 PTN](results/feature_groups/lab_scale/2nd_stage/cross_validation.png)

**Phát hiện.**

1. **PTN: tập Combined giải thích tốt sản lượng.** R² kiểm định chéo là 0,58–0,69 cho HPR và 0,66–0,79 cho MPR.
2. **Mô hình tổ hợp cây ổn định nhất.** RF và XGBoost tốt nhất hoặc gần tốt nhất ở cả hai cách kiểm định. Chúng xử lý được các quan hệ phi tuyến, dạng ngưỡng (ví dụ HPR sụp ở ngày 66) mà không cần tinh chỉnh. KNN tốt cho MPR, vốn có các ngày tụ theo giai đoạn vận hành, nhưng thất bại theo thời gian với HPR (0,00). SVM mặc định thất bại theo thời gian với HPR (0,05).
3. **CV theo thời gian thấp hơn nhiều so với CV xáo trộn** (S1 PTN 0,69 → 0,41; S2 0,79 → 0,53). Một phần điểm xáo trộn đến từ xu hướng chậm của lần chạy và từ các ngày phân tích nội suy có ngày lân cận nằm trong fold huấn luyện. Điểm theo thời gian là điểm thực tế cho một giai đoạn mới, và vẫn dương rõ ràng ở PTN.
4. **Pilot: không dự đoán được HPR** từ 29 ngày (R² CV ≤ 0,00). MPR pilot dự đoán được ở mức vừa phải (SVM 0,51 xáo trộn, RF 0,22 theo thời gian), chủ yếu nhờ pH.

### 4.2.3 Số lượng biến (quét tiền tố GRA)

Mô hình được khớp trên *k* biến đầu theo GRA (`r2_table.csv`, `mse_table.csv`).

**Bảng 5.** Tiền tố tốt nhất của từng mô hình trên phép chia ngẫu nhiên.

| Trang | SVM | DT | RF | XGBoost | KNN |
|---|---|---|---|---|---|
| S1 PTN, *k* tốt nhất (R²) | 4 (0,85) | 8 (0,88) | 4 (0,79) | 9 (0,80) | 4 (0,77) |
| S1 PTN, cả 9 biến (R²) | 0,59 | 0,81 | 0,77 | 0,80 | 0,70 |
| S2 PTN, *k* tốt nhất (R²) | 7 (0,84) | 10 (0,60) | 8 (0,74) | 9 (0,66) | 7 (0,84) |
| S2 PTN, cả 10 biến (R²) | 0,71 | 0,60 | 0,66 | 0,50 | 0,82 |

![R² theo số biến, S1 PTN](results/feature_groups/lab_scale/1st_stage/Combined/r2_vs_feature_count.png)

![R² theo số biến, S2 PTN](results/feature_groups/lab_scale/2nd_stage/Combined/r2_vs_feature_count.png)

![MSE theo số biến, S1 PTN](results/feature_groups/lab_scale/1st_stage/Combined/mse_vs_feature_count.png)

**Đọc kết quả.**

- Ở S1 PTN, bốn biến GRA đầu tiên (hàm lượng H₂, pH, sugar removal, COD removal) đạt R² 0,77–0,85 với SVM, DT, RF và KNN. Thêm các biến Δ và CO₂ (tiền tố 5–9) không cải thiện ổn định và làm SVM giảm xuống 0,50–0,59.
- Ở S2 PTN, đường cong tăng khi ΔORP và hàm lượng CH₄ được thêm vào (*k* = 6–7: R² 0,84 cho SVM và KNN ở *k* = 7). ORP mức, biến SHAP hạng nhất, được thêm cuối cùng vì GRA xếp nó cuối.
- Vì cùng 16 ngày kiểm tra được dùng để chọn *k*, các "tiền tố tốt nhất" này mang tính mô tả, không phải bộ biến tối thiểu đã kiểm chứng.
- Một mô hình gọn gồm **thành phần khí + pH + một chỉ tiêu tải hữu cơ cho mỗi giai đoạn** cho kết quả ngang với toàn bộ tập.

Dòng thời gian sản lượng kèm dự đoán trên các ngày kiểm tra:

![Dòng thời gian 3D, S1 PTN](results/feature_groups/lab_scale/1st_stage/Combined/production_timeline_3d.png)

## 4.3 Biến mức và biến thay đổi theo ngày

**Bảng 6.** R² CV tốt nhất của năm mô hình (`delta_contribution.csv`).

| Trang, mục tiêu | Mức | Δ | Mức + Δ | R² theo thời gian tốt nhất (Mức) | Tỷ lệ SHAP của Δ |
|---|---:|---:|---:|---:|---:|
| S1 PTN, sản lượng | **0,74** | −0,05 | 0,70 | 0,41 | 7 % |
| S1 PTN, thay đổi sản lượng theo ngày | −0,06 | **0,33** | 0,28 | −0,05 | 74 % |
| S1 PTN, thay đổi theo ngày, bỏ H₂ / ΔH₂ | −0,20 | −0,21 | −0,24 | — | — |
| S2 PTN, sản lượng | **0,80** | 0,03 | 0,79 | 0,59 | 10 % |
| S2 PTN, sản lượng, bỏ CH₄ / ΔCH₄ | 0,76 | 0,05 | 0,78 | **0,69** (RF) | 8 % |
| S2 PTN, thay đổi sản lượng theo ngày | −0,12 | 0,09 | −0,16 | −0,11 | 56 % |
| S2 pilot, sản lượng | 0,51 | 0,03 | 0,48 | 0,26 | 9 % |

![Biến mức và biến Δ, S1 PTN](results/feature_groups/lab_scale/1st_stage/delta_contribution.png)

**Phát hiện.**

1. **Sản lượng được giải thích bởi biến mức.** Biến Δ một mình cho R² ≈ 0, và thêm chúng vào không bao giờ làm tăng điểm.
2. **Tín hiệu Δ duy nhất thuộc về công thức sản lượng.** Ở S1 PTN, biến Δ dự đoán được thay đổi HPR theo ngày (R² 0,33) hoàn toàn nhờ ΔH₂ content (r = +0,75 với thay đổi HPR). Bỏ nó đi thì không biến nào dự đoán được thay đổi.
3. **ΔCO₂, ΔpH1 và ΔORP có |r| ≤ 0,17** với sản lượng và với thay đổi của nó, ở cả hai giai đoạn.
4. **Khi bỏ tỷ lệ CH₄, biến mức S2 PTN cho điểm theo thời gian cao nhất trong nghiên cứu (0,69, RF).** Điều này xác nhận ORP, COD removal và pH, các biến trạng thái quá trình, mang thông tin có thể chuyển giao.

**Vì sao.** Hiệu số theo ngày giữ nhiễu đo của hai ngày và mất trạng thái thay đổi chậm của bể, vốn là thứ sản lượng đi theo. Một thay đổi quá trình như bước nhảy pH ảnh hưởng sản lượng trong vài ngày, không phải một bước nhảy cùng ngày.

## 4.4 Chuỗi thời gian: dự báo metan ngày hôm sau

Tệp: [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/).

### 4.4.1 Tính duy trì của MPR

Chuỗi MPR giai đoạn phát triển có tự tương quan mạnh: trễ 1 = 0,86, trễ 3 = 0,79, trễ 7 = 0,53 (`development_mpr_acf.csv`). Sản lượng metan thay đổi chậm, nên "ngày mai ≈ hôm nay" là mốc so sánh mạnh mà mọi mô hình phải vượt qua.

![Tự tương quan MPR](results/coupled_timeseries/lab_scale/Combined/development_mpr_acf.png)

### 4.4.2 So sánh mô hình

**Bảng 7.** Mô hình tốt nhất của mỗi cấu hình, chọn bằng kiểm định tiến (45 ngày kiểm định). Kiểm tra = ngày 66–80 (15 ngày). Kỹ năng = 1 − MSE / MSE(persistence). `selected_models.csv` chứa mô hình tốt nhất mỗi cấu hình; `model_test_metrics.csv` chứa cả ba mô hình.

| Cấu hình | Mô hình | Lịch sử (ngày) | Trễ thượng nguồn (ngày) | Số biến | MSE kiểm định | MSE kiểm tra | MAE kiểm tra | R² kiểm tra | Kỹ năng so với persistence |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Persistence** (được chọn) | — | 1 | — | 1 | **0,0133** | 0,0181 | 0,114 | −0,07 | 0 |
| Lịch sử MPR | Ridge | 3 | — | 3 | 0,0681 | 0,0164 | 0,103 | 0,03 | +9 % |
| Giai đoạn 2 | Ridge | 3 | — | 39 | 0,0871 | 0,0246 | 0,121 | −0,46 | −36 % |
| **Giai đoạn 2 + HPR** | Ridge | 3 | 3 | 42 | 0,0804 | **0,0148** | **0,102** | **0,12** | **+18 %** |
| Giai đoạn 2 + Quá trình | Ridge | 3 | 2 | 84 | 0,0686 | 0,1520 | 0,346 | −7,99 | −740 % |
| Giai đoạn 2 + Cả hai | Ridge | 3 | 2 | 87 | 0,0609 | 0,1596 | 0,354 | −8,45 | −782 % |
| S1 + S2 chọn lọc (S2 ORP, S2 H₂ content) | Ridge | 2 | 2 | 6 | 0,0674 | 0,0167 | 0,105 | 0,01 | +8 % |

RF và XGBoost kém hơn Ridge ở mọi cấu hình (MSE kiểm tra 0,050–0,105, kỹ năng −1,7 đến −4,8). Với 14–45 ngày huấn luyện mỗi fold, mô hình tuyến tính có điều chuẩn tổng quát hóa tốt nhất.

![MSE kiểm tra theo cấu hình](results/coupled_timeseries/lab_scale/Combined/test_mse_comparison.png)

![MSE kiểm định theo cấu hình](results/coupled_timeseries/lab_scale/Combined/validation_mse_comparison.png)

![Dòng thời gian dự báo: giai đoạn 2 với biến thượng nguồn](results/coupled_timeseries/lab_scale/Combined/timeline_stage2_both.png)

![Dự báo được kiểm định chọn (persistence)](results/coupled_timeseries/lab_scale/Combined/selected_forecast_timeline.png)

### 4.4.3 Giá trị của thông tin thượng nguồn

**Bảng 8.** Lợi ích MSE kiểm tra so với cấu hình giai đoạn 2 (dương = tốt hơn), với khoảng bootstrap khối 95 % (`upstream_benefit.csv`).

| Cấu hình | Lợi ích (L/L/d)² | Khoảng 95 % |
|---|---:|---|
| Persistence | +0,0066 | +0,0016 đến +0,0131 |
| Lịch sử MPR | +0,0082 | +0,0065 đến +0,0132 |
| **+ HPR** | **+0,0098** | **+0,0069 đến +0,0152** |
| + Quá trình | −0,1273 | −0,2077 đến −0,0525 |
| + Cả hai | −0,1349 | −0,2239 đến −0,0585 |
| S1 + S2 chọn lọc | +0,0080 | +0,0065 đến +0,0122 |

![Lợi ích thượng nguồn và độ bất định](results/coupled_timeseries/lab_scale/Combined/upstream_benefit_uncertainty.png)

![Chọn độ trễ](results/coupled_timeseries/lab_scale/Combined/delay_validation_mse.png)

**Phát hiện.**

1. **HPR thượng nguồn cải thiện dự báo giai đoạn 2**: sai số giảm 40 % so với chỉ dùng giai đoạn 2, và khoảng tin cậy không chứa 0. Độ trễ tốt nhất là 3 ngày, phù hợp với thời gian lưu của dòng thải giữa hai bể.
2. **Tín hiệu quá trình giai đoạn 1 làm dự báo tệ hơn khoảng 8 lần.** Trong giai đoạn kiểm tra (sự cố cấp liệu, rồi pH 5,5), sugar removal và HPR giai đoạn 1 sụp đổ trong khi MPR đạt mức cao nhất (§4.5.3). Mô hình học trên ngày 6–65 phải ngoại suy và dự báo thấp hơn khoảng 0,34 L/L/d.
3. **Persistence vẫn được kiểm định chọn.** Mô hình học chỉ có 14 ngày huấn luyện ở fold đầu, làm sai số kiểm định của chúng bị thổi phồng.
4. Phần dư kiểm tra của dự báo được chọn không có tự tương quan đáng kể (trễ 1 r = −0,34, chỉ trên 14 cặp; `test_residual_acf.csv`).
5. Dự báo cho ngày chưa quan sát tiếp theo (81) là 1,223 L/L/d, chính là giá trị persistence.

### 4.4.4 Điều gì chi phối mô hình chuỗi thời gian

**Bảng 9.** Tỷ lệ quan trọng có xét độ trễ của từng tín hiệu cho MPR ngày hôm sau, chỉ trên ngày phát triển (`feature_importance_rate.csv`). Nó kết hợp tương quan Spearman của mức, tương quan của thay đổi và mức quan trọng của rừng, mỗi cái ở độ trễ tốt nhất.

| Hạng | Tín hiệu | Giai đoạn | Độ trễ tốt nhất (ngày) | ρ mức | Tỷ lệ quan trọng |
|---:|---|---|---:|---:|---:|
| 1 | S2 ORP | 2 | 2 | −0,68 | 10,4 % |
| 2 | S2 H₂ content | 2 | 1 | −0,44 | 6,5 % |
| 3 | S1 Outlet sugar | 1 | 5 | −0,53 | 6,4 % |
| 4 | S2 COD removal | 2 | 2 | +0,69 | 6,3 % |
| 5 | S2 pH | 2 | 0 | +0,50 | 5,8 % |
| 6 | S1 Sugar removal | 1 | 5 | +0,49 | 5,8 % |
| 7 | S1 Outlet COD | 1 | 0 | −0,33 | 5,4 % |
| 8 | S1 CO₂ content | 1 | 0 | −0,58 | 5,0 % |

![Tỷ lệ quan trọng, MPR ngày hôm sau](results/coupled_timeseries/lab_scale/Combined/feature_importance_rate.png)

**SHAP của các mô hình dự báo.**

- Trong mô hình Ridge S1 + S2 chọn lọc, MPR tại *t* và *t* − 1 chi phối (|SHAP| TB 0,171 và 0,135), tiếp theo là S2 ORP tại *t* và *t* − 1 (0,048; 0,035) (`selected_shap_importance.csv`).
- Trong mô hình "+ Cả hai", sau lịch sử MPR, các biến mạnh nhất là S1 sugar removal và S1 outlet sugar 2–3 ngày trước (`coupled_shap_importance.csv`). Đây là tải hữu cơ thượng nguồn tới giai đoạn 2 với độ trễ. Đó cũng chính là quan hệ đã bị phá vỡ trong giai đoạn kiểm tra.

![SHAP của mô hình dự báo được chọn](results/coupled_timeseries/lab_scale/Combined/selected_shap_beeswarm.png)

![Tương quan có trễ của tín hiệu thượng nguồn với MPR](results/coupled_timeseries/lab_scale/Combined/lagged_correlation.png)

## 4.5 Thiết kế cảm biến

Toàn bộ kết quả: [results/sensor_design/](results/sensor_design/). Mỗi quy mô có một bộ dữ liệu giám sát (`sensor_dataset.csv`/`.xlsx`) với mọi tín hiệu theo ngày, cảm biến của nó, và cờ cho biết mỗi giá trị là đo thật hay nội suy.

**Bản đồ cảm biến** ([sensor_catalog.py](hydrogen_gra/sensor_catalog.py)):

| Cảm biến | Vị trí | Hiện tại | Tín hiệu |
|---|---|---|---|
| Đầu dò pH, ORP S1 / S2 | trong bể | online | pH, ORP |
| Thiết bị phân tích khí + lưu lượng kế S1 / S2 | đường khí | online | tỷ lệ khí, lưu lượng biogas, **HPR / MPR (đầu ra)** |
| Thiết bị phân tích COD/đường nguồn cấp | đầu vào giai đoạn 1 | phân tích PTN | Inlet sugar, Inlet COD |
| Thiết bị phân tích COD/đường giữa hai bể | đầu ra giai đoạn 1 = đầu vào giai đoạn 2 | phân tích PTN | S1 Outlet sugar/COD, và cùng các thiết bị khác cho % loại bỏ S1 và S2 |
| Thiết bị phân tích COD/đường đầu ra S2 | đầu ra giai đoạn 2 | phân tích PTN | S2 Outlet sugar/COD |
| Đầu dò nhiệt độ, VSS (sinh khối) | trong bể | chỉ pilot | Nhiệt độ (online), VSS (phân tích PTN) |

![Sản lượng qua các giai đoạn vận hành PTN](results/sensor_design/lab_scale/operating_periods_timeline.png)

### 4.5.1 A. Cảm biến online có thay được phân tích PTN không?

Soft sensor Ridge và RF ước lượng từng chỉ tiêu COD/đường từ tín hiệu online cùng ngày. Chúng được kiểm tra trên một giai đoạn vận hành chưa thấy và theo thời gian, so với việc mang tiếp giá trị phân tích gần nhất.

- **PTN: không.** Mọi soft sensor đều kém hơn giá trị PTN trước đó (tỷ lệ MAE 1,23–6,56).
- **Pilot: không với COD** (tỷ lệ ≥ 0,98). Một mô hình rừng vượt giá trị trước đó với đường đầu ra S1 (0,57–0,64), nhưng chỉ trên 4–9 ngày kiểm tra.

![Hiệu năng soft sensor](results/sensor_design/lab_scale/soft_sensor_performance.png)

### 4.5.2 B. Giá trị nào đi cùng sản lượng cao?

| Mục tiêu | Tín hiệu | ρ trong giai đoạn (khoảng 95 %) | ρ toàn lần chạy | Đánh giá |
|---|---|---:|---:|---|
| HPR | **S1 ORP** | −0,41 (−0,60 đến −0,12) | −0,38 | Ứng viên: ORP càng âm ↔ càng nhiều H₂ |
| HPR | **S1 Inlet sugar** / Inlet COD | +0,39 / +0,28 | +0,14 / +0,17 | Ứng viên: nguồn cấp đậm hơn ↔ nhiều H₂ hơn |
| HPR | S1 COD removal | +0,32 (+0,05 đến +0,50) | +0,53 | Ứng viên |
| HPR | S1 Outlet sugar / Sugar removal | +0,41 / −0,27 | −0,17 / +0,26 | Đứng vững, ngược xu hướng |
| HPR | S1 pH | +0,10 (−0,06 đến +0,34) | +0,40 | Yếu |
| MPR | **S2 ORP** | −0,24 (−0,53 đến −0,06) | −0,80 | Ứng viên (yếu) |
| MPR | HPR (cùng ngày) | +0,26 (+0,02 đến +0,46) | −0,31 | Đứng vững, ngược xu hướng |
| MPR | S2 COD removal, S2 Outlet COD, S2 pH | khoảng chứa 0 | ±0,72–0,86 | **Chỉ theo xu hướng**: không phải điểm vận hành |

Ứng viên ở pilot: S1 pH (+0,29) và S1 VSS (+0,64) cho HPR; S2 pH (+0,51) và S1 Outlet COD (+0,56) cho MPR.

![Liên hệ với HPR](results/sensor_design/lab_scale/good_range_association_HPR.png)

![Khoảng giá trị tốt cho HPR](results/sensor_design/lab_scale/good_range_values_HPR.png)

### 4.5.3 C. Các thay đổi vận hành đã làm gì?

| Giai đoạn PTN | HPR (khoảng 95 %) | MPR |
|---|---|---|
| 40 % rỉ đường | 6,66 (6,28–7,01) | 0,93 |
| **60 % rỉ đường, pH S1 ≈ 6** | **8,64** (8,33–9,12) | 0,92 |
| Sự cố đường cấp liệu (3 ngày) | 2,06 | 1,07 |
| 60 % rỉ đường, pH S1 5,5 | **1,52** (1,19–1,91) | **1,21** |

- **H₂ tốt nhất:** 60 % rỉ đường ở pH ≈ 6; tăng rỉ đường từ 40 % lên 60 % làm HPR tăng 15 %.
- **Sự cố đường cấp liệu:** HPR −84 %. Việc đổi pH sang 5,5 diễn ra 3 ngày sau, nên không tách được tác động của pH khỏi sự cố.
- **Đánh đổi giữa hai giai đoạn:** MPR cao nhất khi sản lượng H₂ giai đoạn 1 sụp đổ. Đường chưa chuyển hóa đã chuyển sang giai đoạn 2.
- **Pilot:** bịt nắp rò làm HPR đo được tăng 67 %, một phần là do phục hồi phép đo. Sau đó HPR giảm từ ngày 14 dưới 0,25 ml/L chất chống tạo bọt.

![Tác động thay đổi vận hành](results/sensor_design/lab_scale/operating_change_effects.png)

### 4.5.4 D. Mức quan trọng của tín hiệu và thứ tự ưu tiên cảm biến

Hàm lượng H₂/CH₄ và hàm lượng CO₂ giai đoạn 1 bị loại ở đây vì chúng định nghĩa sản lượng.

| Hạng | Tín hiệu HPR (cảm biến) | Tỷ lệ | Hạng trên ngày đo thật | Tín hiệu MPR (cảm biến) | Tỷ lệ |
|---:|---|---:|---:|---|---:|
| 1 | S1 Sugar removal (thiết bị nguồn cấp + giữa hai bể) | 19,6 % | 3 | **S2 ORP** (đầu dò ORP S2) | 18,2 % |
| 2 | S1 Outlet sugar (thiết bị giữa hai bể) | 14,0 % | 5 | S2 Outlet COD (thiết bị đầu ra S2) | 12,8 % |
| 3 | **S1 ORP** (đầu dò ORP S1) | 12,2 % | **1** | S2 COD removal | 10,9 % |
| 4 | S1 Inlet sugar (thiết bị nguồn cấp) | 12,1 % | 6 | HPR (cùng ngày) | 9,6 % |
| 5 | S1 pH | 11,3 % | 2 | S1 pH | 8,9 % |

![Mức quan trọng tín hiệu cảm biến cho HPR](results/sensor_design/lab_scale/feature_importance_HPR.png)

**Thứ tự ưu tiên cảm biến.** Một cảm biến là ưu tiên 1 nếu một tín hiệu của nó nằm trong top 3, đứng vững trong từng giai đoạn vận hành, và chưa được đo online.

| Ưu tiên | PTN | Pilot |
|---|---|---|
| **1. Tích hợp trước** | **Thiết bị phân tích COD/đường giữa hai bể** (54 % tỷ lệ quan trọng HPR và 35 % MPR; không soft-sensor được). **Thiết bị nguồn cấp** (S1 Inlet sugar đứng vững trong giai đoạn). | **Thiết bị phân tích COD/đường giữa hai bể** (44 % HPR / 34 % MPR). **Cảm biến VSS giai đoạn 1** (ρ = +0,64). |
| 2. Ghi liên tục | Đầu dò ORP S2 (MPR #1), đầu dò ORP S1 (HPR #1 trên ngày đo thật) | Đầu dò pH S1 và S2 |
| 3. Kiểm chứng trước | Thiết bị đầu ra S2 (do xu hướng) | Thiết bị nguồn cấp, VSS S2 |
| 4. Thấp hơn | Đầu dò pH, thiết bị phân tích khí + lưu lượng kế | Đầu dò ORP và nhiệt độ, thiết bị phân tích khí |

![Thứ tự ưu tiên cảm biến](results/sensor_design/lab_scale/sensor_priority.png)

**PTN và pilot** ([scale_comparison/](results/sensor_design/scale_comparison/)):

- Giai đoạn 1 tương tự ở cả hai quy mô: tỷ lệ H₂ 38 %, sugar removal ≈ 90 %. Pilot sinh một nửa lượng H₂ trên mỗi lít (3,40 so với 6,71 L/L/d).
- Giai đoạn 2 khác nhiều nhất: COD removal 25 % so với 64 %, tỷ lệ CH₄ 53 % so với 64 %.
- Thiết bị phân tích giữa hai bể là ưu tiên 1 ở cả hai quy mô; thứ tự quan trọng của các tín hiệu chung thì không lặp lại (ρ = −0,68 HPR, −0,07 MPR).

![So sánh tín hiệu PTN và pilot](results/sensor_design/scale_comparison/scale_signal_comparison.png)

---

# 5. Thảo luận: đóng góp của từng phân tích cho quá trình sản xuất

## 5.1 Xếp hạng đặc trưng → biến nào chi phối sản lượng và cần được theo dõi

- **Giai đoạn 1 (H₂).** Sản lượng đi theo **thành phần khí** (H₂ tăng, CO₂ giảm) và **mức độ chuyển hóa cơ chất** (sugar và COD removal).
  - Về vận hành, tỷ lệ H₂/CO₂ từ thiết bị phân tích khí online là chỉ báo nhanh nhất về hiệu quả sinh hydro. Tỷ lệ H₂ giảm hoặc CO₂ tăng báo hiệu quá trình rời khỏi con đường sinh H₂, trước cả khi HPR hằng ngày được tính.
  - Sugar removal là phía cơ chất của cùng cân bằng đó: khi nó giảm, H₂ giảm (từ ngày 66 ở PTN).
- **Giai đoạn 2 (CH₄).** Sản lượng đi theo **trạng thái oxy hóa–khử (ORP)** và **lượng COD thực sự được loại bỏ**.
  - Trong những ngày thuộc một phần tư MPR cao nhất, ORP khoảng −535 mV (trung vị), so với −519 mV ở các ngày còn lại. ORP tăng là cảnh báo sớm về một bể bị oxy hóa, kém sinh metan (lọt khí, quá tải hoặc ức chế).
  - COD removal gắn sản lượng metan với tải mà bể nhận, tức là với giai đoạn 1.
- **Pilot.** Trong các bể pilot còn non, pH (giai đoạn 2) và các tín hiệu tải hữu cơ (giai đoạn 1) dẫn đầu. Trong khởi động, **pH và độ đệm** nên là biến điều khiển chính của giai đoạn 2.
- **Bài học phương pháp.** GRA Deng không phân biệt dấu nên xếp các chỉ báo âm mạnh nhất (CO₂, ORP) cuối cùng. Xếp hạng dùng để chọn cảm biến hoặc biến điều khiển phải giữ dấu, như SHAP và GRA đã căn chỉnh dấu.

## 5.2 Học máy → soft sensor cho sản lượng hằng ngày và bộ đo tối thiểu

- Ở PTN, HPR và MPR cùng ngày có thể ước lượng từ tập Combined với R² 0,69–0,79 (CV xáo trộn), và vẫn 0,41–0,53 cho một giai đoạn mới của lần chạy (CV theo thời gian). Một mô hình RF hoặc XGBoost đã huấn luyện vì vậy có thể làm **soft sensor cho sản lượng**: kiểm tra chéo lưu lượng kế khí và lấp những ngày lưu lượng kế hỏng.
- Quét tiền tố cho thấy **4 biến mỗi giai đoạn** (tỷ lệ khí, pH, một % loại bỏ từ phân tích) đạt độ chính xác ngang toàn bộ tập. Một bảng giám sát tối thiểu là đủ để ước lượng sản lượng.
- Các mô hình cần **% loại bỏ từ phân tích PTN**, vốn chỉ được đo khoảng hai ngày một lần. Đây là nút thắt để chạy mô hình online, và nó chỉ tới cùng thiết bị phân tích giữa hai bể như phần thiết kế cảm biến.
- Ở pilot chưa có mô hình nào tin cậy. Mô hình sản lượng phải được huấn luyện lại cho mỗi bể mới, và pilot cần lần chạy dài hơn (≥ 60 ngày) trước khi học máy hỗ trợ được vận hành.

## 5.3 Chuỗi thời gian → giai đoạn 1 ảnh hưởng giai đoạn 2 thế nào và với độ trễ bao nhiêu

- **MPR có tính duy trì cao** (tự tương quan trễ 1 là 0,86). Vận hành hằng ngày có thể dùng giá trị hôm nay làm dự báo, và mô hình phải vượt mốc đó mới có ích.
- **Giai đoạn 1 tác động lên giai đoạn 2 với độ trễ khoảng 2–3 ngày.** HPR thượng nguồn (trễ 3 ngày) và tín hiệu đường giai đoạn 1 (2–5 ngày) là các biến thượng nguồn hữu ích. Đây là độ trễ thủy lực và sinh học của dòng thải đi từ bể H₂ sang bể CH₄. Nó xác định khoảng thời gian người vận hành có để phản ứng: một xáo trộn ở giai đoạn 1 hôm nay sẽ hiện ra ở giai đoạn 2 sau 2–3 ngày.
- **Thay đổi chế độ vận hành phá vỡ các quan hệ liên giai đoạn đã học.** Khi giai đoạn 1 thất bại (sự cố cấp liệu, pH 5,5), đường chưa chuyển hóa sang giai đoạn 2 và MPR tăng lên cực đại. Dữ liệu phát triển chưa từng có hiện tượng này, nên mô hình dùng tín hiệu quá trình giai đoạn 1 thất bại. Mô hình liên giai đoạn phải được huấn luyện lại sau mỗi thay đổi vận hành, hoặc huấn luyện trên các lần chạy có chứa những sự kiện như vậy.
- **Đánh đổi trong quá trình.** Tổng năng lượng thu hồi phụ thuộc vào nơi cơ chất được chuyển hóa. Thất bại ở giai đoạn 1 được giai đoạn 2 bù một phần, nên một mục tiêu năng lượng tổng (H₂ + CH₄), chứ không riêng HPR, nên định hướng vận hành (giả thuyết H5).

## 5.4 Ý nghĩa tổng hợp cho các thí nghiệm

Ba dòng bằng chứng độc lập gặp nhau ở một điểm đo, **tải hữu cơ rời giai đoạn 1 và vào giai đoạn 2**:

- nó là tín hiệu hạng nhất cho HPR và là biến hàng đầu cho MPR (xếp hạng đặc trưng, §4.1 và §4.5.4);
- các mô hình sản lượng phụ thuộc vào nó (học máy, §4.2);
- nó mang tác động thượng nguồn vào giai đoạn 2 với độ trễ 2–5 ngày (chuỗi thời gian, §4.4.4).

Cảm biến online không thay được nó (§4.5.1). Vì vậy, **thiết bị phân tích COD/đường online giữa hai bể** là bổ sung có ích nhất. Các đầu dò pH, ORP và khí hiện có nên được ghi liên tục, vì chúng là chỉ báo nhanh nhất về trạng thái của từng giai đoạn.

# 6. Giả thuyết cho lần chạy tới

Ghi lại các giả thuyết này cùng phương pháp phân tích **trước** lần chạy tới, để việc xác nhận khách quan.

| # | Giả thuyết | Cách kiểm tra | Bằng chứng ở đây |
|---|---|---|---|
| H1 | Thiết bị phân tích tải hữu cơ online giữa hai bể mang thông tin mà cảm biến hiện tại không có | Lắp song song với phân tích PTN hằng ngày; kiểm tra độ khớp và liệu nó có cải thiện MPR ngày hôm sau so với persistence | §4.1, §4.4.4, §4.5; ưu tiên 1 ở cả hai quy mô |
| H2 | pH S1 6,0 cho nhiều H₂ hơn pH 5,5 ở 60 % rỉ đường | Luân phiên các khối pH ≥ 7 ngày, mỗi khối lặp lại | 8,64 so với 1,52 L/L/d, lẫn với sự cố cấp liệu |
| H3 | ORP S1 càng âm cho thấy càng nhiều H₂ | Ghi ORP liên tục; kiểm tra xem nó có đi trước HPR | ρ trong giai đoạn −0,41; HPR #1 trên ngày đo thật |
| H4 | Nguồn cấp đậm hơn làm tăng H₂ trong cùng điều kiện vận hành | Bước thay đổi nồng độ cấp liệu ở tỷ lệ rỉ đường và pH cố định | Inlet sugar ρ +0,39 |
| H5 | Chuyển hóa thấp ở giai đoạn 1 làm tăng CH₄ ở giai đoạn 2 (cơ chất chuyển sang) | Thay đổi mức chuyển hóa giai đoạn 1; đo cân bằng năng lượng cả hai giai đoạn | MPR cao nhất trong giai đoạn HPR thấp; tín hiệu quá trình thất bại trong dự báo |
| H6 | ORP S2 càng âm cho thấy càng nhiều CH₄ | Như H3, cho giai đoạn 2 | SHAP 60 % (§4.1.2); ρ trong giai đoạn −0,24 |
| H7 | Sinh khối giai đoạn 1 (VSS) đi theo sản lượng H₂ | VSS hằng ngày cùng một cảm biến sinh khối online thử nghiệm ở pilot | Pilot ρ +0,64 |
| H8 | Chất chống tạo bọt silicone 0,25 ml/L ức chế H₂ | Luân phiên liều chống tạo bọt với nắp đã bịt kín | HPR pilot giảm từ ngày 14 |
| H9 | Hiệu quả giai đoạn 2 của pilot bị giới hạn bởi thời gian khởi động | Chạy pilot ≥ 60 ngày với nguồn cấp không đổi | COD removal S2 pilot 25 % sau 29 ngày |

Về sáng chế, xem [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md).

# 7. Hạn chế

- **Mỗi quy mô một lần chạy.** Mỗi thay đổi vận hành xảy ra một lần, theo thứ tự cố định. Khác biệt PTN–pilot không chỉ do quy mô.
- **Phân tích PTN thưa.** Có 35 ngày phân tích ở PTN và 15 ở pilot; các ngày còn lại là đường thẳng nội suy, làm lợi cho các biến phân tích trong CV xáo trộn và SHAP. So sánh với CV theo thời gian và `rank_measured_only`.
- **Thành phần khí một phần là mục tiêu.** HPR = lưu lượng khí × tỷ lệ H₂. Mức quan trọng SHAP của nó là thật nhưng không độc lập; §4.3 và xếp hạng thiết kế cảm biến loại nó ra.
- **Tập kiểm tra ngắn.** 16 / 6 ngày kiểm tra ngẫu nhiên và 15 ngày kiểm tra dự báo cho độ bất định lớn; khoảng bootstrap coi các khối 3 ngày là độc lập.
- **Lần chạy pilot ngắn** (29 ngày). Điểm học máy của nó không diễn giải được, và không thể dự báo.
- **Giả định về tiêu đề pilot.** Các cột `CH4` giai đoạn 1 được đọc là H₂; cần người phụ trách thí nghiệm xác nhận.

# 8. Kết luận

1. Tập đầu vào **Combined** (8–10 biến mỗi giai đoạn: tỷ lệ khí, pH, ORP, sugar và COD removal, và thay đổi theo ngày của chúng) mô tả được cả hai giai đoạn. Giá trị mức mang thông tin; thay đổi theo ngày không thêm gì ngoài công thức H₂.
2. **Xếp hạng đặc trưng:**
   - HPR PTN đi theo tỷ lệ H₂ (+), sugar removal (+) và tỷ lệ CO₂ (−);
   - MPR PTN đi theo ORP (−) và COD removal (+);
   - MPR pilot đi theo pH (+).
   GRA Deng xếp sai các chỉ báo âm và nên được kết hợp với SHAP.
3. **Học máy:** RF và XGBoost cho ước lượng cùng ngày ổn định nhất ở PTN (R² CV 0,69 / 0,79; theo thời gian 0,41 / 0,53). Bốn biến mỗi giai đoạn là đủ. Dữ liệu pilot quá ngắn.
4. **Chuỗi thời gian:**
   - MPR có tính duy trì cao;
   - HPR thượng nguồn với độ trễ 3 ngày cải thiện dự báo giai đoạn 2 thêm 40 %;
   - tín hiệu quá trình giai đoạn 1 thất bại khi chế độ vận hành thay đổi.
   Giai đoạn 1 tác động lên giai đoạn 2 với độ trễ 2–3 ngày.
5. **Cho quá trình:** lắp thiết bị phân tích COD/đường online giữa hai bể, ghi pH/ORP/khí liên tục, và kiểm tra H1–H9 trong một lần chạy tới đã đăng ký trước.

# Phụ lục. Bản đồ tệp

| Thư mục | Nội dung |
|---|---|
| [results/feature_groups/](results/feature_groups/)`<scale>/<stage>/` | `cross_validation.csv/.png` (năm mô hình, CV xáo trộn và theo thời gian), `delta_contribution.csv/.png` (biến mức và biến Δ) |
| `…/<stage>/Combined/` | `combined_features.csv` (mọi biến: mô tả, thống kê, xếp hạng GRA/SHAP/r), `gra_vs_shap.png`, `gra_ranking.png`, `gra_sensitivity.csv`, `shap_beeswarm.png`, một biểu đồ phân tán cho mỗi biến (`variable_*.png`), `r2_table`/`mse_table` và đường cong theo tiền tố, biểu đồ kiểm tra từng mô hình, `r2_model_comparison.png`, `production_timeline_3d.png`, CSV dự đoán |
| [results/coupled_timeseries/lab_scale/Combined/](results/coupled_timeseries/lab_scale/Combined/) | Dự báo MPR ngày hôm sau: ứng viên, mô hình được chọn, chỉ số kiểm tra, dòng thời gian, chẩn đoán độ trễ và tự tương quan, lợi ích bootstrap, tỷ lệ quan trọng, SHAP, tương quan liên giai đoạn |
| [results/sensor_design/](results/sensor_design/)`<scale>/` | Bộ dữ liệu giám sát, soft sensor (A), khoảng giá trị tốt (B), giai đoạn và thay đổi vận hành (C), mức quan trọng GRA + SHAP và ưu tiên cảm biến (D) |
| [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/) | So sánh PTN và pilot |
| `results/run_manifest.json` | Mã băm nguồn, phiên bản, thời gian chạy và số tệp |
