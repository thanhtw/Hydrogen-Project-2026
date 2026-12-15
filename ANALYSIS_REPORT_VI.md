# Sản lượng hydro và metan trong quá trình kỵ khí hai giai đoạn: đặc trưng nào quan trọng, tác động ra sao, và giai đoạn 1 có dự đoán được giai đoạn 2 không

*Bản dịch tiếng Việt của [ANALYSIS_REPORT.md](ANALYSIS_REPORT.md). Tên biến, tên tệp và nhãn trong biểu đồ được giữ nguyên tiếng Anh để khớp với kết quả. Số thập phân dùng dấu phẩy (ví dụ 0,83). Cách chạy mã: [README.md](README.md). Mọi con số do `python -m hydrogen_gra.pipeline` tạo ra và có thể truy lại theo tệp CSV được nêu bên cạnh.*

**Ký hiệu**

| Ký hiệu | Ý nghĩa |
|---|---|
| S1 / S2 | Giai đoạn 1 (bể sinh H₂) / giai đoạn 2 (bể sinh CH₄) |
| HPR / MPR | Đầu ra của S1 / S2: tốc độ sinh hydro / metan (L khí trên L bể mỗi ngày, L/L/d) |
| Đặc trưng | Các cột đầu vào gốc trong tệp Excel (thành phần khí, pH, ORP, % loại bỏ đường/COD và thay đổi theo ngày) |
| Mức / Δ | Giá trị trong ngày / thay đổi theo ngày (hôm nay − hôm qua) |
| CV | Kiểm định chéo (cross-validation) |
| PTN | Quy mô phòng thí nghiệm (2 L + 2 L); pilot: 60 L + 550 L |

## Tóm tắt

Quá trình phân hủy kỵ khí hai giai đoạn nước thải rỉ đường được vận hành ở quy mô PTN (2 L + 2 L, 81 ngày) và pilot (60 L + 550 L, 29 ngày). Giai đoạn 1 (S1) sinh hydro, đầu ra là HPR; giai đoạn 2 (S2) sinh metan, đầu ra là MPR. Mỗi giai đoạn được mô tả bằng các đặc trưng đầu vào ghi trong tệp: thành phần khí, pH, thế oxy hóa–khử (ORP), % loại bỏ đường và COD, và thay đổi theo ngày của chúng (8–10 đặc trưng mỗi giai đoạn).

Nghiên cứu trả lời ba câu hỏi chính.

**Q1. Đặc trưng nào quan trọng nhất?** Các đặc trưng được xếp hạng bằng phân tích quan hệ xám (GRA) và giá trị SHAP của Random Forest.
- S1 PTN → HPR: hàm lượng H₂ (61 % mức quan trọng SHAP) và sugar removal (21 %).
- S2 PTN → MPR: ORP (60 %) và COD removal (23 %).
- Pilot: COD removal và pH (S1); pH (S2, 71 %).
- GRA không phân biệt dấu của quan hệ và bất đồng với SHAP.

**Q2. Các đặc trưng tác động lên đầu ra của từng giai đoạn ra sao?**
- S1 PTN: HPR tăng mạnh khi tỷ lệ H₂ tăng từ ~30 % lên ~40 % (+4,9 L/L/d từ tứ phân vị thấp lên cao) và khi sugar removal vượt ~88 % (+1,35 L/L/d).
- S2 PTN: MPR cao hơn ~0,6 L/L/d khi ORP dưới khoảng −515 mV so với khi trên mức đó, và tăng khi COD removal vượt ~72 %.
- Giá trị mức mang tác động; thay đổi theo ngày không thêm gì.

**Q3. Đặc trưng và đầu ra của S1 có dự đoán được đầu ra của S2 không?** Không qua các điều kiện vận hành. Trong một điều kiện ổn định có một tín hiệu nhỏ nhưng thật.
- Đặc trưng S1 cùng ngày giải thích MPR PTN khi CV xáo trộn (R² 0,74). Kiểm tra giả dược cho thấy đó là thời điểm chung:
  - riêng nhãn giai đoạn vận hành đã cho 0,74;
  - dữ liệu S1 dịch đi một tuần vẫn cho trung bình 0,60 (p = 0,12).
  - Dự đoán các ngày sau thất bại (R² theo thời gian −0,37 đến −0,84). Một giai đoạn bị giữ lại đạt R² +0,27, so với +0,62 từ đặc trưng riêng của S2.
- Quan hệ cả lần chạy là âm (r −0,40 với HPR), nhưng đây là **nghịch lý Simpson**:
  - riêng các giai đoạn đã giải thích 78 % phương sai MPR, và dấu âm chỉ đúng giữa các giai đoạn;
  - **trong** từng giai đoạn quan hệ là dương (HPR +0,16 đến +0,42; dương ở 6 trên 7 giai đoạn).
- Trong giai đoạn, đặc trưng S1 giải thích ~30 % MPR ngày-qua-ngày (giả dược p = 0,005), và dữ liệu S1 từ 1–2 ngày trước bổ sung cho đặc trưng riêng của S2 (R² 0,25 → 0,57).
- Kiểm tra kiểu Granger có hiệu chỉnh giai đoạn cho thấy HPR dẫn trước MPR 1 ngày, theo chiều dương nhưng yếu (ΔR² 1 %, Holm p = 0,026). Chiều ngược, tức đối chứng âm, không có ý nghĩa.
- Các mô hình dự báo ngày hôm sau (Ridge, Random Forest, XGBoost; 522 cấu hình, kiểm định tiến):
  - chỉ dữ liệu S1 cho R² kiểm tra −6,9 đến −45;
  - persistence được kiểm định chọn;
  - HPR thượng nguồn giúp dự báo S2 (sai số −40 %) chỉ nhờ một lần chuyển chế độ trong cửa sổ kiểm tra.
- Khi hạ pH S1, giai đoạn 1 chuyển đi lượng đường gấp năm lần và MPR tăng 31 %, nhưng giai đoạn 2 chỉ bù 13 % năng lượng H₂ đã mất; tổng năng lượng giảm một nửa.
- **Vậy nên dự đoán giai đoạn 2 thế nào.** Biến dự đoán tốt nhất trước 1–3 ngày là giá trị gần đây của chính MPR cộng các phép đo hằng ngày của giai đoạn 2 (pH, ORP, tỷ lệ khí; Ridge khớp lại hằng ngày). Trên 48–50 dự báo trượt, nó vượt persistence 16 %, 21 % và 10 %, kèm khoảng 80 % trung thực; mức lợi chưa có ý nghĩa thống kê. Thêm tín hiệu giai đoạn 1 làm kết quả kém đi.

**Dự báo HPR và MPR trước 1–2 ngày từ các đặc trưng xếp hạng cao (§6.4).** Dự báo trượt (48 mỗi tầm, PTN, dữ liệu đã tiền xử lý) dùng 5 đặc trưng hàng đầu của các ngày t, t−1, t−2 và t−3 cùng giá trị gần đây của chính đầu ra.
- **MPR:** ngày mạnh là **hôm qua (t−1)**. MPR ngày mai cải thiện +8 % so với persistence với 5 đặc trưng SHAP đầu, và **+14,5 %** với 5 đặc trưng GRA đầu (khoảng 95 % +5,5…+21,6 %). Khi dự báo trước hai ngày, số đọc ngày t−3 giúp nhiều nhất (+10 %).
  - ORP và pH tác động trong 1 ngày; COD removal tác động sau 2–3 ngày.
- **HPR:** không ngày nào trước đó thêm được một cách tin cậy (tốt nhất: hôm qua, +4 %, trong nhiễu). "Ngày mai = hôm nay" tốt ngang.
- Quá khứ của chính đầu ra là đầu vào cần nhất.

Các kết quả cùng chỉ tới tải hữu cơ chuyển giữa hai bể là phép đo đáng được chú ý nhất: nó chỉ được phân tích khoảng 2 ngày một lần, nhưng lại là đặc trưng xếp hạng cao nhất của giai đoạn 1 và là thứ giai đoạn 1 chuyển sang giai đoạn 2.

## Các câu hỏi chính và câu trả lời

| # | Câu hỏi | Trả lời trên dữ liệu hiện có | Mục |
|---|---|---|---|
| Q1 | **Xếp hạng:** đặc trưng nào quan trọng nhất cho đầu ra S1 (HPR) và S2 (MPR)? | **S1 PTN:** H₂ content > sugar removal > CO₂ content > COD removal. **S2 PTN:** ORP > COD removal. **S1 pilot:** COD removal > pH > sugar removal. **S2 pilot:** pH. Đặc trưng thay đổi theo ngày đứng thấp ở mọi nơi. | [§4](#4-q1-xếp-hạng-mức-quan-trọng-của-đặc-trưng) |
| Q2 | **Tác động:** mỗi đặc trưng thay đổi đầu ra S1, S2 thế nào (chiều, độ lớn, hình dạng)? | S1: tỷ lệ H₂ cao hơn, loại bỏ đường và COD triệt để hơn → nhiều H₂ hơn, với ngưỡng gần 35–40 % H₂ và 88 % sugar removal. S2: ORP khử hơn (< −515 mV) và COD removal cao (> 72 %) → nhiều CH₄ hơn. Giai đoạn vận hành tốt nhất: 60 % rỉ đường ở pH S1 ≈ 6. | [§5](#5-q2-tác-động-của-đặc-trưng-lên-đầu-ra-giai-đoạn-1-và-giai-đoạn-2) |
| — | Đặc trưng dự đoán đầu ra của chính giai đoạn đó tốt đến đâu? | PTN: R² CV 0,69 (HPR, RF) và 0,79 (MPR, KNN); 0,41 / 0,53 cho các ngày sau. HPR pilot không dự đoán được (29 ngày). | [§6](#6-đặc-trưng-dự-đoán-đầu-ra-của-chính-giai-đoạn-tốt-đến-đâu) |
| — | Đặc trưng xếp hạng cao có dự báo được HPR và MPR trước 1–2 ngày không, và ngày nào trước đó quan trọng? | Chỉ khi đi cùng quá khứ của chính đầu ra. **MPR:** đặc trưng hôm qua (ngày t−1) là ngày mạnh nhất (+8 % với 5 đặc trưng SHAP đầu, +14,5 % với 5 đặc trưng GRA đầu, có ý nghĩa). ORP/pH tác động trong 1 ngày; COD removal tác động sau 2–3 ngày. **HPR:** không ngày nào thêm được một cách tin cậy; "ngày mai = hôm nay" tốt ngang. Pilot: không gì vượt persistence. | [§6.4](#64-dự-báo-hpr-và-mpr-trước-12-ngày-từ-các-đặc-trưng-xếp-hạng-cao-ngày-nào-quan-trọng) |
| Q3 | **S1 → S2:** đặc trưng và đầu ra S1 có dự đoán được đầu ra S2 không? | **Không qua các điều kiện vận hành:** R² xáo trộn 0,74 bằng của riêng nhãn giai đoạn (giả dược p = 0,12); R² khi bỏ một giai đoạn +0,27 so với +0,62 của đặc trưng riêng S2; dự báo ngày hôm sau chỉ từ S1 thất bại (R² kiểm tra ≤ −6,9). Quan hệ âm cả lần chạy là hiệu ứng giữa các giai đoạn (nghịch lý Simpson). **Trong một điều kiện**, S1 giải thích ~30 % MPR ngày-qua-ngày, dẫn trước nó ~1 ngày với dấu dương, và bổ sung cho dữ liệu S2 ở trễ 1–2 (R² 0,25 → 0,57). Hạ pH S1 đưa lượng đường gấp 5 lần sang S2, nhưng S2 chỉ bù 13 % năng lượng H₂ đã mất. **Để dự đoán MPR**, dùng các ngày gần nhất của nó + pH, ORP và tỷ lệ khí S2 (+16 % ngày hôm sau so với persistence, khoảng 80 %); tín hiệu S1 không giúp. | [§7](#7-q3-đặc-trưng-và-đầu-ra-giai-đoạn-1-có-dự-đoán-được-đầu-ra-giai-đoạn-2-không) |
| Q4 | Ý nghĩa cho quá trình; đặc trưng nào đáng được chú ý nhất? | Theo dõi tỷ lệ H₂/CO₂ ở S1 và ORP ở S2 hằng ngày; tải hữu cơ giữa hai bể (S1 outlet sugar, sugar removal) mang mức quan trọng lớn nhất ở cả hai quy mô mà chỉ được phân tích khoảng 2 ngày một lần. | [§8](#8-những-đặc-trưng-nào-đáng-được-chú-ý-nhất), [§9](#9-thảo-luận-đóng-góp-cho-quá-trình-sản-xuất) |

**Phạm vi.** Mỗi quy mô có một lần chạy, và mỗi thay đổi vận hành chỉ xảy ra một lần, lẫn với thời gian. Kết quả mô tả các lần chạy này. Chúng là **giả thuyết cho thí nghiệm tiếp theo, không phải hiệu ứng nhân quả hay điểm vận hành đã kiểm chứng** ([§11](#11-hạn-chế)).

---

# 1. Giới thiệu

Trong quá trình hai giai đoạn, giai đoạn 1 (sinh axit, pH ≈ 5,5–6) chuyển đường thành H₂, CO₂ và axit béo bay hơi; giai đoạn 2 (sinh metan, pH ≈ 7,3) chuyển dòng ra giai đoạn 1 thành CH₄. Hai giai đoạn liên kết với nhau: phần nào giai đoạn 1 không chuyển hóa sẽ chảy sang giai đoạn 2. Người vận hành đọc online thành phần khí, pH và ORP, nhưng tải hữu cơ (COD và đường) đến từ phân tích phòng thí nghiệm, hai ngày một lần hoặc thưa hơn.

Nghiên cứu hỏi:

- **Q1.** Đặc trưng đã ghi nào quan trọng nhất cho đầu ra của từng giai đoạn?
- **Q2.** Mỗi đặc trưng thay đổi đầu ra của giai đoạn 1 và 2 theo chiều nào và bao nhiêu?
- **Q3.** Đặc trưng và đầu ra của giai đoạn 1 có dự đoán được đầu ra giai đoạn 2, cùng ngày hoặc ngày hôm sau không?
- **Q4.** Các câu trả lời có ý nghĩa gì cho vận hành, và đặc trưng nào đáng được chú ý nhất?

Quy trình theo Wang và cộng sự, *Int. J. Hydrogen Energy* 68 (2024) 388–397 (GRA → SHAP → năm mô hình trên các tiền tố GRA). Nghiên cứu bổ sung kiểm định chéo, độ lớn tác động, phân tích giai đoạn 1 → giai đoạn 2, dự báo chuỗi thời gian nhân quả và bước xác định các đặc trưng cần chú ý.

# 2. Dữ liệu

## 2.1 Các lần chạy

| Quy mô | Bể | Lần chạy phân tích | Số ngày mỗi giai đoạn sau tiền xử lý | Ngày có phân tích COD/đường | Chia ngẫu nhiên (seed 42) |
|---|---|---|---:|---:|---|
| PTN | 2 L + 2 L | ngày 0–80 | 79 | 35 | 63 huấn luyện / 16 kiểm tra |
| Pilot | 60 L + 550 L | lần chạy chính thức, ngày 0–28; bỏ lần khởi động hỏng 5 ngày | 29 | 15 | 23 / 6 |

Đầu ra là HPR (giai đoạn 1) và MPR (giai đoạn 2), tính bằng L/L/d. Trang giai đoạn 1 pilot ghi cột khí là `CH4 conetnt` / `Methane production rate`, nhưng chứa tỷ lệ H₂ và HPR. Bộ đọc đổi tên tiêu đề, giữ nguyên giá trị.

**Các giai đoạn vận hành PTN:**

| Ngày | Điều kiện |
|---|---|
| 0–12 | khởi động |
| 13–19 | HRT giai đoạn 2 là 144 h |
| 20–36 | 20 % rỉ đường |
| 37–50 | 40 % rỉ đường |
| 51–65 | 60 % rỉ đường, pH S1 ≈ 6 |
| 66–68 | sự cố đường cấp liệu |
| 69–80 | 60 % rỉ đường, pH S1 5,5 |

## 2.2 Đặc trưng của từng giai đoạn

Các đặc trưng là các cột đầu vào gốc của tệp, được đánh dấu ở hàng 1 mỗi trang. Mỗi trang còn có residual sugar %, residual COD % và ΔpH2_normalization. Đây là biến đổi chính xác của sugar removal % (100 − removal), COD removal % và pH (pH − tham chiếu) (|r| = 1,000). Vì vậy mỗi tín hiệu chỉ được dùng một lần, ở dạng trực tiếp (`reencodings_dropped` trong `.analysis/feature_analysis/<scale>/<stage>/analysis.json`).

**Loại đặc trưng.**

- Đặc trưng **mức** là giá trị trong ngày.
- Đặc trưng **Δ** là hôm nay trừ hôm qua, do người vận hành tính. ΔpH1 được nhân 100 ở ba trang.

**Nguồn đo.**

- Tỷ lệ khí từ thiết bị phân tích khí, pH và ORP từ thiết bị phân tích pH và ORP. Tất cả đều được đọc mỗi ngày một lần.
- % loại bỏ từ phân tích phòng thí nghiệm đầu vào và đầu ra: loại bỏ = 100 × (vào − ra) / vào.

Bảng đầy đủ: `feature_table.csv`, ví dụ [S1 PTN](results/feature_analysis/lab_scale/1st_stage/feature_table.csv).

**Bảng 1a. S1 PTN (bể H₂) → HPR: 9 đặc trưng**

| Cột | Đặc trưng | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Mức | % | Thiết bị phân tích khí | 79 / 0 | 36,6 ± 9,9 | 16,9 đến 55,8 |
| E | ΔH₂ content | Δ | % | Thiết bị phân tích khí | 79 / 0 | −0,41 ± 3,75 | −14,63 đến 11,71 |
| H | CO₂ content | Mức | % | Thiết bị phân tích khí | 79 / 0 | 50,9 ± 8,9 | 32,3 đến 69,8 |
| I | ΔCO₂ content | Δ | % | Thiết bị phân tích khí | 79 / 0 | 0,2 ± 6,7 | −14,8 đến 30,1 |
| K | pH | Mức | – | Thiết bị phân tích pH | 79 / 0 | 5,89 ± 0,21 | 5,41 đến 6,36 |
| M | ΔpH1 | Δ | đơn vị pH × 100 | Thiết bị phân tích pH | 79 / 0 | −0,7 ± 16,5 | −62,0 đến 73,0 |
| Q | ΔORP | Δ | mV | Thiết bị phân tích ORP | 79 / 0 | 0,0 ± 15,2 | −51,0 đến 30,0 |
| W | Sugar removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 35 / 44 | 91,9 ± 6,1 | 75,1 đến 98,2 |
| AA | COD removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 35 / 44 | 11,5 ± 4,9 | 2,3 đến 21,4 |

HPR trên 79 ngày: 6,24 ± 3,22 L/L/d (0,52–14,55). ORP mức của giai đoạn 1 không được đánh dấu là đặc trưng ở trang này, chỉ có thay đổi theo ngày.

**Bảng 1b. S2 PTN (bể CH₄) → MPR: 10 đặc trưng**

| Cột | Đặc trưng | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Mức | % | Thiết bị phân tích khí | 79 / 0 | 0,92 ± 0,19 | 0,89 đến 2,63 |
| E | ΔH₂ content | Δ | % | Thiết bị phân tích khí | 76 / 3 | 0,00 ± 0,27 | −1,71 đến 1,67 |
| G | CH₄ content | Mức | % | Thiết bị phân tích khí | 79 / 0 | 64,1 ± 4,4 | 44,8 đến 72,8 |
| H | ΔCH₄ content | Δ | % | Thiết bị phân tích khí | 79 / 0 | 0,0 ± 5,0 | −21,0 đến 24,7 |
| O | pH | Mức | – | Thiết bị phân tích pH | 79 / 0 | 7,33 ± 0,22 | 6,35 đến 7,62 |
| Q | ΔpH1 | Δ | đơn vị pH × 100 | Thiết bị phân tích pH | 79 / 0 | 0,3 ± 13,0 | −59,0 đến 54,0 |
| T | ORP | Mức | mV | Thiết bị phân tích ORP | 79 / 0 | −517,6 ± 20,2 | −540,0 đến −439,0 |
| U | ΔORP | Δ | mV | Thiết bị phân tích ORP | 79 / 0 | −0,4 ± 7,7 | −35,0 đến 40,0 |
| AA | Sugar removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 35 / 44 | 80,0 ± 8,3 | 52,4 đến 94,1 |
| AE | COD removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 35 / 44 | 58,8 ± 19,2 | 14,8 đến 89,4 |

MPR: 0,81 ± 0,32 L/L/d (0,07–1,44).

**Bảng 1c. S1 pilot → HPR: 8 đặc trưng**

| Cột | Đặc trưng | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | H₂ content | Mức | % | Thiết bị phân tích khí | 29 / 0 | 38,3 ± 5,3 | 31,6 đến 52,4 |
| E | ΔH₂ content | Δ | % | Thiết bị phân tích khí | 29 / 0 | −0,60 ± 2,91 | −9,30 đến 4,90 |
| H | pH | Mức | – | Thiết bị phân tích pH | 29 / 0 | 6,19 ± 0,19 | 5,76 đến 6,55 |
| J | ΔpH1 | Δ | đơn vị pH × 100 | Thiết bị phân tích pH | 29 / 0 | −17,3 ± 91,2 | −481,0 đến 43,0 |
| M | ORP | Mức | mV | Thiết bị phân tích ORP | 29 / 0 | −466,4 ± 79,6 | −544,0 đến −98,0 |
| N | ΔORP | Δ | mV | Thiết bị phân tích ORP | 29 / 0 | 5,3 ± 109,0 | −402,0 đến 400,0 |
| T | Sugar removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 15 / 14 | 88,4 ± 3,9 | 71,5 đến 91,4 |
| X | COD removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 15 / 14 | 17,8 ± 3,0 | 12,8 đến 23,0 |

HPR: 3,64 ± 1,40 L/L/d (0,72–6,34).

**Bảng 1d. S2 pilot → MPR: 8 đặc trưng**

| Cột | Đặc trưng | Loại | Đơn vị | Nguồn đo | Ngày đo / nội suy | TB ± ĐLC | Khoảng |
|---|---|---|---|---|---:|---:|---:|
| D | CH₄ content | Mức | % | Thiết bị phân tích khí | 29 / 0 | 50,3 ± 6,2 | 30,0 đến 59,7 |
| E | ΔCH₄ content | Δ | % | Thiết bị phân tích khí | 29 / 0 | 0,04 ± 4,97 | −20,97 đến 9,40 |
| H | pH | Mức | – | Thiết bị phân tích pH | 29 / 0 | 7,08 ± 0,28 | 6,30 đến 7,34 |
| I | ΔpH1 | Δ | đơn vị pH | Thiết bị phân tích pH | 29 / 0 | 0,03 ± 0,11 | −0,38 đến 0,24 |
| K | ORP | Mức | mV | Thiết bị phân tích ORP | 29 / 0 | −494,0 ± 14,3 | −522,0 đến −458,0 |
| L | ΔORP | Δ | mV | Thiết bị phân tích ORP | 29 / 0 | −3,7 ± 21,3 | −94,0 đến 26,0 |
| R | Sugar removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 15 / 14 | 44,4 ± 13,7 | 22,7 đến 77,4 |
| V | COD removal | Mức | % | Phân tích phòng thí nghiệm (khoảng 2 ngày một lần) | 15 / 14 | 24,1 ± 10,6 | 5,1 đến 41,5 |

MPR: 0,57 ± 0,24 L/L/d (0,11–0,87).

**Nhận xét.**

- Giai đoạn 1 là sinh axit ở cả hai quy mô: pH 5,9–6,2, tỷ lệ H₂ 37–38 %, sugar removal ≈ 90 %. COD removal thấp (12–18 %) vì đường thành axit béo hòa tan chứ không rời khỏi pha lỏng.
- Giai đoạn 2 loại phần lớn COD còn lại ở PTN (59 %) nhưng ít ở pilot (24 %).
- Ở PTN, 44/79 giá trị phân tích mỗi giai đoạn là nội suy; ở pilot là 14/29.

## 2.3 Tiền xử lý và dữ liệu thiếu

Mọi giá trị đã ghi được dùng nguyên trạng. Ghi chú vận hành như `排氣管線未接，數據缺失` (ngày 58, PTN) không làm thay đổi hay loại bỏ giá trị nào. Ô trống được điền như bài báo mẫu (Wang và cộng sự, 2024, §2.1):

- **Phương pháp:** `interpolate()` tuyến tính của pandas theo thời gian nuôi, trong từng lần chạy; các lần chạy không bao giờ được nối với nhau.
- **Đặc trưng:** điền theo chiều thuận mặc định của pandas; chủ yếu ảnh hưởng các chỉ tiêu phân tích.
- **Đầu ra:** chỉ điền giữa hai ngày có đo, không ngoại suy.
- **Bị loại:** các dòng vẫn thiếu sau khi điền (ngày 0–1 ở PTN).

# 3. Phương pháp

## 3.1 Xếp hạng (Q1)

1. **GRA Deng.** Đặc trưng và đầu ra được chuẩn hóa min–max rồi chia cho trung bình, ξ = 0,5; cấp quan hệ là trung bình các hệ số. GRA được tính **chỉ trên dòng huấn luyện**. Biến thể chỉ min–max dùng để kiểm tra độ nhạy (`gra_sensitivity.csv`).
2. **SHAP.** Random Forest (100 cây, seed 42) khớp trên 80 % dòng huấn luyện với mọi đặc trưng. Giá trị TreeSHAP đổi về L/L/d; việc tái tạo dự đoán được kiểm tra (sai số < 10⁻⁶). Mức quan trọng là |SHAP| trung bình, kèm tỷ lệ phần trăm.
3. **Tương quan.** Pearson r và Spearman ρ cho chiều của quan hệ, điều GRA không cho.

## 3.2 Tác động của từng đặc trưng (Q2)

1. **Độ lớn tác động.** Trung bình SHAP trên các ngày đặc trưng nằm ở tứ phân vị cao, trừ trung bình SHAP ở tứ phân vị thấp, tính bằng L/L/d. Nó trả lời: "đưa đặc trưng này từ mức thấp lên mức cao, đầu ra dự đoán thay đổi bao nhiêu?" Dương nghĩa là đặc trưng làm tăng đầu ra.
2. **Hình dạng.** Biểu đồ phụ thuộc SHAP (`shap_dependence.png`) cho bốn đặc trưng đầu, kèm đường trung bình trượt.
3. **Quan hệ thô.** Biểu đồ phân tán từng đặc trưng với đầu ra (`variable_*.png`).
4. **Mức so với Δ.** Mỗi tập được chấm với năm mô hình cho đầu ra và thay đổi theo ngày của nó.
5. **Giá trị vận hành.** Sản lượng theo giai đoạn vận hành và liên hệ trong giai đoạn.

## 3.3 Mô hình học máy cho đầu ra của chính giai đoạn

| Mô hình | Thiết lập |
|---|---|
| SVM | `SVR` của scikit-learn, nhân RBF, C = 1, ε = 0,1 (mặc định) |
| DT | `DecisionTreeRegressor`, không tỉa, seed 42 |
| RF | `RandomForestRegressor`, 100 cây, seed 42 |
| XGBoost | `XGBRegressor`, 100 cây, độ sâu 6, tốc độ học 0,3 |
| KNN | `KNeighborsRegressor`, k = 5, trọng số đều |

**Kiểm định.**

- Chia ngẫu nhiên 80/20 theo bài báo, với mô hình trên *k* đặc trưng đầu theo GRA.
- CV xáo trộn 10 × 5-fold.
- CV theo thời gian (5 khối ngày liên tiếp): ước lượng chặt hơn cho một giai đoạn mới.

## 3.4 Giai đoạn 1 → giai đoạn 2, cùng ngày và có độ trễ (Q3)

Với mỗi quy mô, dòng giai đoạn 1 của ngày *t* − *trễ* (trễ = 0, 1, 2, 3 ngày, cùng lần chạy) được đặt cạnh MPR giai đoạn 2 ngày *t* ([cross_stage.py](hydrogen_gra/cross_stage.py)).

**Các tập đầu vào.**

| Tập đầu vào | Đặc trưng |
|---|---|
| **S1 HPR** | chỉ đầu ra S1 |
| **S1 features** | chỉ đặc trưng S1 |
| **S1 features + HPR** | cả hai: kiểm tra trực tiếp Q3 |
| **S2 features** | đặc trưng S2 ngày *t*: mốc tham chiếu, tức trạng thái riêng của S2 giải thích được bao nhiêu |
| **S2 + S1** | đặc trưng S2 cộng mọi thông tin S1 |

**Chấm điểm.**

- Năm mô hình được chấm bằng CV xáo trộn 5 × 5-fold và CV theo thời gian 5-fold.
- Mọi tập của một độ trễ dùng cùng các ngày đã căn chỉnh.
- Một RF với S1 features + HPR (trễ 0) được giải thích bằng SHAP.
- Tương quan Pearson của từng tín hiệu S1 với MPR được liệt kê cho mỗi độ trễ.

**Liên kết là thật, hay chỉ là lịch vận hành chung?** Hai bể đi qua cùng các giai đoạn vận hành (§2.1), nên sáu phép kiểm tra nữa tách tín hiệu S1 → S2 khỏi hiệu ứng giai đoạn ([cross_stage_tests.py](hydrogen_gra/cross_stage_tests.py)). Mỗi ngày được gán giai đoạn theo ngày của giai đoạn 2.

1. **Phân rã.** Mỗi tín hiệu S1 được tương quan với MPR theo ba cách: cả lần chạy; trong giai đoạn (trừ trung bình giai đoạn khỏi cả hai chuỗi); và giữa các trung bình giai đoạn. η² là phần phương sai MPR mà riêng các giai đoạn giải thích.
2. **Dịch giả dược.** R² CV xáo trộn của RF (S1 features + HPR, trễ 0) được so với:
   - cùng mô hình nhưng các dòng S1 bị **dịch vòng** ≥ 7 ngày, giữ xu hướng và tự tương quan nhưng phá cách ghép ngày;
   - riêng nhãn giai đoạn;
   - riêng số thứ tự ngày.
3. **Bỏ một giai đoạn.** Huấn luyện trên các giai đoạn khác, dự đoán giai đoạn bị giữ lại (Ridge α = 10 và RF); R² gộp và MAE theo giai đoạn. Mốc so sánh là MPR trung bình của các giai đoạn khác.
4. **Dự đoán trong giai đoạn.** R² CV (Ridge, 5 × 5-fold) của MPR đã trừ trung bình giai đoạn từ đầu vào đã trừ trung bình giai đoạn. Giả dược xoay vòng các dòng S1 bên trong mỗi giai đoạn (200 lần).
5. **Kiểm tra kiểu Granger.** Kiểm định F của OLS lồng nhau: MPR(*t* + 1) theo MPR(*t*), MPR(*t* − 1) ± một tín hiệu S1 lấy *L* = 1–5 ngày trước ngày mục tiêu, có và không có biến giả giai đoạn.
   - Hiệu chỉnh Holm trên năm độ dẫn.
   - **Đối chứng âm:** chiều ngược MPR → HPR ngày hôm sau, điều không thể xảy ra về mặt vật lý trong quá trình nối tiếp một chiều.
6. **Cơ chất và năng lượng theo giai đoạn.** Đường và COD đầu ra S1 (ngày có đo) và năng lượng từ cả hai giai đoạn (LHV 10,8 kJ/L H₂, 35,8 kJ/L CH₄).

## 3.5 Dự báo chuỗi thời gian MPR ngày hôm sau (Q3)

Đây là phiên bản nhân quả, chặt chẽ của Q3. Cuối ngày *t*, dự báo MPR ngày *t* + 1 chỉ với thông tin có đến ngày *t* (chỉ PTN; lần chạy pilot 29 ngày quá ngắn) ([coupled_data.py](hydrogen_gra/coupled_data.py), [coupled_evaluation.py](hydrogen_gra/coupled_evaluation.py)).

### 3.5.1 Cách xây dựng đầu vào

- **Mẫu.** Một mẫu cho mỗi ngày quyết định *t* có MPR đo được ngày *t* + 1: 75 mẫu (ngày mục tiêu 6–80).
- **Lịch sử *h*.** Số ngày quá khứ của mỗi tín hiệu: *h* = 1 chỉ dùng ngày *t*; *h* = 3 dùng *t*, *t* − 1, *t* − 2.
- **Độ trễ thượng nguồn *d*.** Tín hiệu giai đoạn 1 lấy từ các ngày *t* − *d* … *t* − *d* − *h* + 1, *d* = 0–3. Dòng ra giai đoạn 1 cần thời gian để tới và tác động lên giai đoạn 2, nên độ trễ được chọn chứ không giả định.
- **Không nhìn trước.** Chỉ tiêu phân tích được mang tiếp từ lần đo gần nhất, không nội suy, vì nội suy sẽ dùng giá trị tương lai. Mỗi chỉ tiêu có thêm đặc trưng "tuổi" (số ngày từ lần đo). Đặc trưng Δ không bao giờ được mang tiếp.
- **Các khối đầu vào.**
  - lịch sử MPR;
  - đặc trưng S2;
  - HPR thượng nguồn;
  - đặc trưng S1 thượng nguồn cùng COD/đường đầu ra S1.

### 3.5.2 Các cấu hình

| Cấu hình | Khối | Câu hỏi được trả lời |
|---|---|---|
| **S1: chỉ HPR** | HPR thượng nguồn | Đầu ra S1 một mình có dự báo được MPR ngày mai không? |
| **S1: chỉ đặc trưng** | đặc trưng S1 thượng nguồn | Đặc trưng S1 một mình thì sao? |
| **S1: đặc trưng + HPR** | cả hai khối S1 | Mọi thông tin từ S1 thì sao? |
| Persistence | MPR(*t*) | Mốc so sánh: ngày mai = hôm nay |
| Lịch sử MPR | MPR(*t*), …, MPR(*t* − *h* + 1) | Quá khứ của MPR có giúp không? |
| Giai đoạn 2 | lịch sử MPR + đặc trưng S2 | Giai đoạn 2 tự biết gì về mình |
| Giai đoạn 2 + HPR | + HPR thượng nguồn | Đầu ra S1 có **thêm** gì cho S2 không? |
| Giai đoạn 2 + Quá trình | + đặc trưng S1 | Đặc trưng S1 có thêm gì không? |
| Giai đoạn 2 + Cả hai | + cả hai khối S1 | Toàn bộ S1 có thêm gì không? |
| S1 + S2 chọn lọc | *k* (1–8) tín hiệu đầu theo tỷ lệ quan trọng có xét trễ, tính trong từng fold huấn luyện | Một tập nhỏ được chọn có tốt hơn không? |

### 3.5.3 Các mô hình dự báo

Mọi mô hình học đều chuẩn hóa đầu vào (và mục tiêu) bằng thống kê của các ngày huấn luyện; giá trị thiếu thay bằng trung vị huấn luyện.

1. **Persistence:** MPR̂(*t* + 1) = MPR(*t*). Không có tham số. Vì MPR thay đổi chậm (tự tương quan trễ 1 là 0,86), đây là mốc mà mọi mô hình phải vượt. Kỹ năng = 1 − MSE(mô hình) / MSE(persistence).
2. **Hồi quy Ridge** (α = 10): mô hình tuyến tính MPR̂ = β₀ + Σ βⱼ zⱼ, với zⱼ là đầu vào đã chuẩn hóa. Hệ số tối thiểu hóa Σ(y − ŷ)² + α Σ βⱼ².
   - Hình phạt co các hệ số về 0. Điều này cần thiết vì có tới 87 đầu vào trễ tương quan mạnh nhưng chỉ có 14–60 ngày huấn luyện.
   - Mỗi βⱼ đọc là "thay đổi L/L/d của MPR ngày mai khi đầu vào *j* tăng 1 độ lệch chuẩn".
   - Ridge có thể ngoại suy tuyến tính ra ngoài khoảng huấn luyện.
3. **Random Forest** (80 cây, độ sâu ≤ 3, ≥ 3 ngày mỗi lá): trung bình nhiều cây hồi quy nông, nắm được ngưỡng và tương tác. Dự đoán là trung bình các giá trị ngày huấn luyện nên **không thể dự báo ra ngoài khoảng đã thấy khi huấn luyện**.
4. **XGBoost** (60 cây tăng cường, độ sâu 2, tốc độ học 0,05, phạt L2 λ = 5): cộng dần các cây nhỏ, mỗi cây sửa phần dư của trước. Thiết lập được chọn thận trọng cho chuỗi ngắn, và có cùng giới hạn khoảng như RF.

### 3.5.4 Lựa chọn và kiểm tra

- **Chia dữ liệu.** 60 mẫu đầu (ngày mục tiêu 6–65) là giai đoạn phát triển; 15 mẫu cuối (66–80) là giai đoạn kiểm tra giữ nguyên.
- **Kiểm định tiến.** Trong giai đoạn phát triển dùng cửa sổ mở rộng (`TimeSeriesSplit`, 3 fold, cách 1 ngày): huấn luyện trên các ngày đến một mốc, kiểm định trên khối kế tiếp, rồi mở rộng. Tổng cộng có 45 dự báo kiểm định.
- **Lưới.** Lịch sử *h* ∈ {1, 2, 3} × trễ *d* ∈ {0–3} × top-*k* ∈ {1–8} × ba mô hình = **522 ứng viên**.
- **Lựa chọn.** Với mỗi cấu hình, chọn ứng viên có MSE kiểm định gộp thấp nhất. Ứng viên đó được khớp lại trên cả 60 ngày phát triển và chấm **một lần** trên 15 ngày kiểm tra.
- **Độ bất định.** Chênh lệch sai số so với cấu hình giai đoạn 2 có khoảng 95 % từ bootstrap khối 3 ngày (1000 lần).

### 3.5.5 Dự báo đầu ra giai đoạn 2 theo gốc trượt (§7.6)

Phép kiểm tra 15 ngày ở trên chỉ phủ một chế độ. Để đánh giá MPR dự đoán được thế nào trong thực tế, một đánh giá **gốc trượt** được chạy trên phần lớn lần chạy ([stage2_prediction.py](hydrogen_gra/stage2_prediction.py)).
- Cuối mỗi ngày *t* từ ngày 30 trở đi (pilot: ngày 12), mọi mô hình được khớp lại trên các ngày đã biết mục tiêu. Nó dự báo MPR ở *t* + 1, *t* + 2 và *t* + 3.
- Chỉ dùng tín hiệu **online** đã biết vào ngày *t*. Các tập đầu vào kết hợp ba ngày gần nhất của MPR (AR) với các phép đo hằng ngày của S2, tín hiệu S1, hoặc độ lệch của tín hiệu S1 khỏi trung bình trượt 7 ngày.
- Mọi tập dùng Ridge (α = 10), và AR + S2 dùng thêm Random Forest. Kỹ năng được đo so với persistence, kèm khoảng bootstrap khối trượt 3 ngày.
- Khoảng dự đoán 80 % lấy từ các sai số trước đó của chính mô hình.
- Quan hệ của mỗi tín hiệu với MPR được báo cáo cả lần chạy và trong giai đoạn vận hành, chỉ trên ngày có đo.

## 3.6 Đặc trưng cần chú ý

Mọi biến được ghi, kể cả những biến không đánh dấu như COD đầu vào/đầu ra và ORP giai đoạn 1, đều được liệt kê kèm nguồn giá trị và tần suất có sẵn. Bốn phân tích tiếp theo:

- **A.** Các phép đo hằng ngày có thay được từng chỉ tiêu COD/đường không?
- **B.** Liên hệ Spearman cả lần chạy so với trong từng giai đoạn, kèm khoảng bootstrap khối 3 ngày.
- **C.** Sản lượng theo từng giai đoạn vận hành.
- **D.** Tỷ lệ quan trọng GRA căn chỉnh dấu + SHAP, gộp thành danh sách cần chú ý.

---

# 4. Q1: Xếp hạng mức quan trọng của đặc trưng

### 4.1 S1 PTN → HPR

| Đặc trưng | Cấp GRA (hạng) | \|SHAP\| TB L/L/d (tỷ lệ) | Hạng SHAP | Pearson r |
|---|---:|---:|---:|---:|
| H₂ content | 0,885 (1) | 1,82 (61 %) | 1 | 0,79 |
| Sugar removal | 0,828 (3) | 0,621 (21 %) | 2 | 0,46 |
| CO₂ content | 0,678 (9) | 0,236 (8 %) | 3 | −0,55 |
| COD removal | 0,818 (4) | 0,150 (5 %) | 4 | 0,65 |
| ΔORP | 0,759 (7) | 0,063 (2 %) | 5 | −0,05 |
| ΔH₂ content | 0,780 (5) | 0,032 (1 %) | 6 | 0,10 |
| pH | 0,836 (2) | 0,026 (1 %) | 7 | 0,55 |
| ΔpH1 | 0,775 (6) | 0,024 (1 %) | 8 | 0,09 |
| ΔCO₂ content | 0,742 (8) | 0,015 (1 %) | 9 | −0,08 |

![GRA và SHAP, S1 PTN](results/feature_analysis/lab_scale/1st_stage/gra_vs_shap.png)

### 4.2 S2 PTN → MPR

| Đặc trưng | Cấp GRA (hạng) | \|SHAP\| TB L/L/d (tỷ lệ) | Hạng SHAP | Pearson r |
|---|---:|---:|---:|---:|
| ORP | 0,955 (10) | 0,224 (60 %) | 1 | −0,75 |
| COD removal | 0,992 (1) | 0,085 (23 %) | 2 | 0,85 |
| ΔORP | 0,984 (6) | 0,020 (5 %) | 3 | 0,11 |
| H₂ content | 0,957 (9) | 0,009 (2 %) | 4 | 0,00 |
| pH | 0,989 (2) | 0,007 (2 %) | 5 | 0,65 |
| CH₄ content | 0,981 (7) | 0,006 (2 %) | 6 | −0,23 |
| ΔCH₄ content | 0,984 (4) | 0,006 (2 %) | 7 | −0,02 |
| ΔH₂ content | 0,984 (3) | 0,006 (2 %) | 8 | 0,09 |
| Sugar removal | 0,980 (8) | 0,004 (1 %) | 9 | −0,15 |
| ΔpH1 | 0,984 (5) | 0,004 (1 %) | 10 | −0,12 |

![GRA và SHAP, S2 PTN](results/feature_analysis/lab_scale/2nd_stage/gra_vs_shap.png)

### 4.3 S1 pilot → HPR và S2 pilot → MPR

| Đặc trưng S1 pilot | Tỷ lệ SHAP | r | | Đặc trưng S2 pilot | Tỷ lệ SHAP | r |
|---|---:|---:|---|---|---:|---:|
| COD removal | 33 % | 0,48 | | pH | 71 % | 0,76 |
| pH | 26 % | 0,37 | | ΔCH₄ content | 7 % | 0,12 |
| Sugar removal | 13 % | 0,35 | | ΔORP | 6 % | 0,31 |
| ΔH₂ content | 10 % | 0,03 | | ORP | 5 % | −0,29 |
| H₂ content | 8 % | 0,12 | | Sugar removal | 4 % | 0,32 |
| ΔORP | 5 % | −0,07 | | COD removal | 3 % | 0,60 |
| ORP | 3 % | −0,12 | | CH₄ content | 2 % | 0,57 |
| ΔpH1 | 2 % | 0,41 | | ΔpH1 | 2 % | −0,09 |

![GRA và SHAP, S1 pilot](results/feature_analysis/pilot_scale/1st_stage/gra_vs_shap.png)

Mô hình S1 pilot không tổng quát hóa (§6), nên xếp hạng chỉ mang tính tham khảo. MPR S2 pilot bị pH chi phối khi bể sinh metan còn non hồi phục độ đệm.

### 4.4 Mức đồng thuận giữa các phương pháp

| Trang | Spearman ρ, hạng GRA so với hạng SHAP | Spearman ρ, GRA (min–max + TB) so với GRA (min–max) | Bị GRA xếp cuối dù \|r\| > 0,5 |
|---|---:|---:|---|
| S1 PTN | 0,40 | 0,60 | CO₂ content (r = −0,55) |
| S2 PTN | −0,13 | 0,53 | ORP (r = −0,75) |
| S1 pilot | −0,02 | 0,24 | — |
| S2 pilot | 0,17 | 0,90 | — |

GRA Deng (1) không phân biệt dấu nên xếp cuối các tín hiệu âm rõ nhất (CO₂, ORP), và (2) chia cho trung bình làm nén các cấp (mười cấp S2 PTN nằm trong 0,955–0,992).

**Trả lời Q1.**

- **S1 PTN:** HPR do tỷ lệ H₂ trong biogas và mức chuyển hóa đường chi phối (cộng lại 82 % mức quan trọng), sau đó là tỷ lệ CO₂ và COD removal.
- **S2 PTN:** MPR do ORP và COD removal chi phối (83 %).
- **Pilot:** tải hữu cơ và pH dẫn đầu.
- **Đặc trưng Δ** đứng thấp ở mọi giai đoạn.
- **Phương pháp:** quyết định dùng SHAP cùng tương quan có dấu.

# 5. Q2: Tác động của đặc trưng lên đầu ra giai đoạn 1 và giai đoạn 2

## 5.1 Độ lớn tác động

**Bảng 3.** Tác động = trung bình SHAP ở tứ phân vị cao của đặc trưng trừ tứ phân vị thấp, tính bằng L/L/d đầu ra (`feature_table.csv`, cột `effect_low_to_high_quartile_L_per_L_per_day`). Hình dạng đọc từ `shap_dependence.png`.

| Giai đoạn | Đặc trưng | Tác động thấp → cao (L/L/d) | Chiều | Hình dạng tác động |
|---|---|---:|---|---|
| S1 PTN → HPR | H₂ content | **+4,93** | tăng HPR | Hình chữ S: phẳng dưới ~30 %, tăng dốc từ 30 % đến 40 %, bão hòa trên ~40 % |
| | Sugar removal | **+1,35** | tăng HPR | Bậc ở ~88 %: dưới đó −1,3 L/L/d, trên đó +0,2 đến +0,7 |
| | COD removal | +0,46 | tăng HPR | Tăng dần, dốc hơn trên ~17 % |
| | CO₂ content | +0,38 | không đơn điệu | Nhỏ: hơi âm dưới 50 %, đỉnh ở 52–57 %, sau đó phẳng. Tương quan thô âm (r = −0,55) vì H₂ và CO₂ cùng chia biogas: khi đã biết tỷ lệ H₂, CO₂ thêm rất ít |
| | ΔORP | −0,17 | nhỏ | — |
| | pH | −0,01 | không có khi đã biết các biến khác | pH tương quan với HPR (r = 0,55) nhưng thông tin đã có trong các đặc trưng khí và phân tích |
| S2 PTN → MPR | ORP | **−0,59** | ORP càng âm, MPR càng tăng | Ngưỡng ở ~−515 mV: dưới đó +0,15 đến +0,2, trên đó −0,4 L/L/d |
| | COD removal | **+0,18** | tăng MPR | Phẳng tới ~72 %, sau đó bậc lên +0,2 |
| | ΔORP | +0,03 | nhỏ | — |
| | pH | +0,02 | nhỏ khi đã có ORP và COD | — |
| S1 pilot → HPR | COD removal | +0,89 | tăng HPR | Tăng trên ~19 % |
| | pH | +0,66 | tăng HPR | Bậc ở pH ≈ 6,1: dưới đó −0,4, trên đó +0,2 đến +0,3 |
| S2 pilot → MPR | pH | +0,42 | tăng MPR | pH cao hơn (hồi phục về 7,3) đi cùng nhiều CH₄ hơn |

![Tác động của các đặc trưng đầu, S1 PTN](results/feature_analysis/lab_scale/1st_stage/shap_dependence.png)

![Tác động của các đặc trưng đầu, S2 PTN](results/feature_analysis/lab_scale/2nd_stage/shap_dependence.png)

![Tác động của các đặc trưng đầu, S1 pilot](results/feature_analysis/pilot_scale/1st_stage/shap_dependence.png)

![SHAP beeswarm, S1 PTN](results/feature_analysis/lab_scale/1st_stage/shap_beeswarm.png)

![SHAP beeswarm, S2 PTN](results/feature_analysis/lab_scale/2nd_stage/shap_beeswarm.png)

**Diễn giải.**

- **Giai đoạn 1.** Sản lượng hydro chuyển giữa trạng thái thấp và cao.
  - Trạng thái cao có tỷ lệ H₂ trên ~40 % và sugar removal trên ~88 %.
  - Tỷ lệ H₂ một phần là công thức đầu ra (HPR = lưu lượng biogas × tỷ lệ H₂ ÷ thể tích). Vì vậy nó là chỉ báo trực tiếp nhất, không phải nguyên nhân độc lập.
  - Sugar và COD removal là phía cơ chất: khi chuyển hóa giảm, H₂ giảm.
- **Giai đoạn 2.** Sản lượng metan chuyển theo trạng thái oxy hóa–khử.
  - Dưới khoảng −515 mV bể đủ khử cho vi khuẩn sinh metan, và MPR cao hơn ~0,6 L/L/d so với trên mức đó.
  - COD removal trên ~72 % đánh dấu những ngày giai đoạn 2 chuyển phần lớn tải thành CH₄.

## 5.2 Giá trị mức và thay đổi theo ngày

**Bảng 4.** R² CV tốt nhất của năm mô hình (`delta_contribution.csv`).

| Trang, mục tiêu | Mức | Δ | Mức + Δ | Tỷ lệ SHAP của Δ |
|---|---:|---:|---:|---:|
| S1 PTN, sản lượng | **0,74** | −0,05 | 0,70 | 7 % |
| S1 PTN, thay đổi sản lượng theo ngày | −0,06 | **0,33** | 0,28 | 74 % |
| S1 PTN, thay đổi theo ngày, bỏ H₂ / ΔH₂ | −0,20 | −0,21 | −0,24 | — |
| S2 PTN, sản lượng | **0,80** | 0,03 | 0,79 | 10 % |
| S2 PTN, sản lượng, bỏ CH₄ / ΔCH₄ | 0,76 | 0,05 | 0,78 | 8 % |
| S2 pilot, sản lượng | 0,51 | 0,03 | 0,48 | 9 % |

![Mức và Δ, S1 PTN](results/feature_analysis/lab_scale/1st_stage/delta_contribution.png)

**Phát hiện.**

- Sản lượng đi theo **mức** của đặc trưng.
- Thay đổi theo ngày một mình cho R² ≈ 0. Tín hiệu duy nhất của chúng, ΔH₂ → thay đổi HPR (r = +0,75), thuộc về công thức HPR.

## 5.3 Giá trị vận hành đi cùng đầu ra cao

**Sản lượng theo giai đoạn vận hành PTN:**

| Giai đoạn | HPR (khoảng 95 %) | MPR |
|---|---|---|
| 40 % rỉ đường | 6,66 (6,28–7,01) | 0,93 |
| **60 % rỉ đường, pH S1 ≈ 6** | **8,64** (8,33–9,12) | 0,92 |
| Sự cố đường cấp liệu (3 ngày) | 2,06 | 1,07 |
| 60 % rỉ đường, pH S1 5,5 | **1,52** (1,19–1,91) | **1,21** |

![Sản lượng qua các giai đoạn vận hành PTN](results/feature_focus/lab_scale/operating_periods_timeline.png)

**Liên hệ trong từng giai đoạn** (sau khi bỏ trung bình mỗi giai đoạn; khoảng bootstrap khối 95 %):

| Đầu ra | Tín hiệu | ρ trong giai đoạn (khoảng 95 %) | ρ toàn lần chạy | Đánh giá |
|---|---|---:|---:|---|
| HPR | **ORP S1** | −0,41 (−0,60 đến −0,12) | −0,38 | ORP càng âm ↔ càng nhiều H₂ |
| HPR | **Đường đầu vào S1** / COD đầu vào | +0,39 / +0,28 | +0,14 / +0,17 | nguồn cấp đậm hơn ↔ nhiều H₂ hơn |
| HPR | COD removal S1 | +0,32 (+0,05 đến +0,50) | +0,53 | đứng vững |
| MPR | **ORP S2** | −0,24 (−0,53 đến −0,06) | −0,80 | đứng vững (yếu) |
| MPR | HPR (cùng ngày) | +0,26 (+0,02 đến +0,46) | −0,31 | đứng vững, ngược xu hướng |
| MPR | COD removal S2, COD đầu ra S2, pH S2 | khoảng chứa 0 | ±0,72–0,86 | **chỉ theo xu hướng** |

![Liên hệ với HPR](results/feature_focus/lab_scale/good_range_association_HPR.png)

**Trả lời Q2.**

- **Giai đoạn 1:** HPR tăng theo tỷ lệ H₂ (ngưỡng ~35–40 %), sugar removal (~88 %), COD removal và ORP S1 âm hơn.
  - Giai đoạn tốt nhất là 60 % rỉ đường ở pH ≈ 6 (8,64 L/L/d); tăng rỉ đường từ 40 % lên 60 % thêm 15 %.
  - Sau sự cố đường cấp liệu và việc chuyển sang pH 5,5, HPR giảm 84 %; không tách được hai nguyên nhân này.
- **Giai đoạn 2:** MPR tăng khi ORP khử hơn (dưới ~−515 mV) và COD removal trên ~72 %.
- Thay đổi theo ngày không có tác động cùng ngày.

# 6. Đặc trưng dự đoán đầu ra của chính giai đoạn tốt đến đâu

### 6.1 Chia kiểm tra ngẫu nhiên (mọi đặc trưng)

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

![Dự đoán và đo, S2 PTN, KNN](results/feature_analysis/lab_scale/2nd_stage/KNN_predicted_vs_measured.png)

### 6.2 Kiểm định chéo (mọi đặc trưng)

| Trang | SVM | DT | RF | XGBoost | KNN |
|---|---|---|---|---|---|
| S1 PTN, xáo trộn | 0,63 ± 0,03 | 0,58 ± 0,13 | **0,69 ± 0,04** | 0,69 ± 0,06 | 0,63 ± 0,04 |
| S1 PTN, theo thời gian | 0,05 | 0,25 | 0,30 | **0,41** | 0,00 |
| S2 PTN, xáo trộn | 0,75 ± 0,01 | 0,66 ± 0,05 | 0,79 ± 0,02 | 0,77 ± 0,02 | **0,79 ± 0,02** |
| S2 PTN, theo thời gian | 0,33 | 0,09 | **0,53** | 0,32 | 0,47 |
| S1 pilot, xáo trộn | −0,10 | −0,84 | −0,07 | −0,57 | 0,00 |
| S1 pilot, theo thời gian | −0,49 | −0,82 | −0,19 | −0,73 | −0,25 |
| S2 pilot, xáo trộn | **0,51** | −0,01 | 0,32 | 0,04 | 0,18 |
| S2 pilot, theo thời gian | −0,03 | −0,72 | **0,22** | −0,12 | −0,24 |

![R² kiểm định chéo, S1 PTN](results/feature_analysis/lab_scale/1st_stage/cross_validation.png)

![R² kiểm định chéo, S2 PTN](results/feature_analysis/lab_scale/2nd_stage/cross_validation.png)

### 6.3 Số lượng đặc trưng (quét tiền tố GRA)

| Trang | SVM | DT | RF | XGBoost | KNN |
|---|---|---|---|---|---|
| S1 PTN, *k* tốt nhất (R²) | 4 (0,85) | 8 (0,88) | 4 (0,79) | 9 (0,80) | 4 (0,77) |
| S2 PTN, *k* tốt nhất (R²) | 7 (0,84) | 10 (0,60) | 8 (0,74) | 9 (0,66) | 7 (0,84) |

![R² theo số đặc trưng, S1 PTN](results/feature_analysis/lab_scale/1st_stage/r2_vs_feature_count.png)

**Phát hiện.**

- **PTN:** đặc trưng giải thích tốt đầu ra của chính giai đoạn (R² CV 0,69 / 0,79; theo thời gian 0,41 / 0,53).
- **Mô hình tốt nhất:** các mô hình tổ hợp cây (RF, XGBoost) ổn định nhất.
- **Số đặc trưng:** bốn đặc trưng mỗi giai đoạn (tỷ lệ khí, pH, một % loại bỏ từ phân tích) là đủ.
- **HPR pilot:** không dự đoán được từ 29 ngày.

## 6.4 Dự báo HPR và MPR trước 1–2 ngày từ các đặc trưng xếp hạng cao: ngày nào quan trọng?

§6.1–6.3 ước lượng đầu ra của **cùng** ngày. Khi vận hành, mục tiêu là dự báo đầu ra **ngày mai (t + 1) hoặc ngày kia (t + 2)** từ các đặc trưng quan trọng nhất, và biết **ngày nào trước đó** của các đặc trưng ấy mang tín hiệu. Mục này kiểm tra điều đó cho cả hai giai đoạn.

**Phương pháp** (`ranked_forecast.py`, kết quả trong [results/ranked_forecast/](results/ranked_forecast/)).

1. **Dữ liệu.** Các ngày lấy từ bước tiền xử lý của dự án (§2.3): ô thiếu được lấp bằng nội suy tuyến tính trong từng lần chạy, giống mọi phân tích khác. Các ngày trước lần phân tích đầu tiên bị loại.
2. **Đầu vào.** 5 đặc trưng xếp hạng cao nhất của mỗi giai đoạn theo |SHAP| trung bình (xếp hạng Q1, §4), mỗi đặc trưng lấy ở ngày t, t−1, t−2 và t−3, cộng đầu ra của chính giai đoạn ở ngày t, t−1, t−2 ("đầu ra của chính nó").
   - S1 PTN: H₂ content, sugar removal, CO₂ content, COD removal, ΔORP.
   - S2 PTN: ORP, COD removal, ΔORP, H₂ content, pH.
   - 5 đặc trưng đứng đầu theo GRA được chạy để kiểm tra.
3. **Dự báo gốc trượt.**
   - Cuối mỗi ngày t, mô hình Ridge (α = 10, đầu vào chuẩn hóa) được khớp lại trên các ngày đã biết đích. Nó dự báo đầu ra ngày t + 1 và t + 2.
   - Kết quả là 48 (1 ngày) và 47 (2 ngày) dự báo PTN cho các ngày 33–80, qua năm giai đoạn vận hành, và 16 / 15 ở pilot.
   - Mỗi mô hình dự đoán **mức thay đổi** so với hôm nay rồi cộng vào đầu ra hôm nay. Vì vậy mô hình bị kéo về "đầu ra giữ nguyên" (persistence), không phải về trung bình lần chạy.
4. **Kỹ năng.** Kỹ năng = 1 − MSE / MSE(persistence): > 0 nghĩa là tốt hơn giả định ngày mai bằng hôm nay. Khoảng 95 % lấy từ bootstrap khối trượt 3 ngày.
5. **Ngày nào quan trọng.** Ba góc nhìn:
   - (a) **từng ngày một:** đầu ra của chính nó + đặc trưng hàng đầu chỉ của ngày t, chỉ t−1, chỉ t−2 hoặc chỉ t−3;
   - (b) **cửa sổ mở rộng:** các ngày t…t−1, t…t−2, t…t−3;
   - (c) **loại bỏ:** bỏ từng ngày khỏi mô hình đầy đủ (ngày t…t−3) và ghi lại thay đổi sai số.
   - r trễ giữa mỗi đặc trưng ở ngày t − k và đầu ra ở ngày t + H (khoảng cách = H + k) được báo cáo trên cả lần chạy và trong giai đoạn vận hành. Trọng số Ridge cho biết chiều tác động của từng đặc trưng ở từng ngày.

![Ngày nào của các đặc trưng hàng đầu giúp nhiều nhất (mọi quy mô)](results/ranked_forecast/strongest_day_summary.png)

*Bảng 6.4a. PTN, kỹ năng so với persistence (%) của 5 đặc trưng SHAP hàng đầu theo ngày (khoảng 95 % trong ngoặc). Đầu ra của chính nó = đầu ra của giai đoạn ở ngày t, t−1, t−2.*

| Đầu vào | HPR, 1 ngày | HPR, 2 ngày | MPR, 1 ngày | MPR, 2 ngày |
|---|---:|---:|---:|---:|
| Chỉ đầu ra của chính nó | −6 | −23 | **+4** (+1…+8) | 0 |
| + đặc trưng ngày t | −4 | −12 | +5 | +6 |
| + đặc trưng ngày t−1 | **+4** (−27…+17) | −1 | **+8** (0…+13) | +7 |
| + đặc trưng ngày t−2 | +2 | **+5** (−123…+20) | +8 | +5 |
| + đặc trưng ngày t−3 | −3 | −27 | +4 | **+10** (−1…+18) |
| + các ngày t…t−1 | −1 | −5 | +1 | +4 |
| + các ngày t…t−3 (đầy đủ) | −22 | −19 | −2 | −2 |
| Đặc trưng t…t−3, không có đầu ra của chính nó | −67 | −113 | −13 | −19 |
| Persistence, MAE (L/L/d) | 0,56 | 0,80 | 0,097 | 0,116 |

![S1 PTN: ngày nào của đặc trưng hàng đầu giúp dự báo HPR](results/ranked_forecast/lab_scale/1st_stage/day_importance.png)

**HPR (S1 PTN): không ngày nào trước đó thêm được một cách tin cậy; chính giá trị HPR mang dự báo.**

- **Ngày đơn lẻ tốt nhất: hôm qua (t−1) khi dự báo trước 1 ngày (+4 %), ngày t−2 khi dự báo trước 2 ngày (+5 %).** Cả hai khoảng tin cậy đều chứa 0. Đặc trưng hôm nay (ngày t) làm dự báo kém đi một chút (−4 %, −12 %).
- **Thêm nhiều ngày làm kết quả kém đi.** Mô hình đầy đủ (ngày t…t−3) thua persistence (−22 %, −19 %), và bỏ bất kỳ ngày nào cũng làm nó tốt lên. Với 48 dự báo, các đầu vào thêm chỉ khớp nhiễu.
- **Quá khứ của chính HPR là đầu vào quan trọng.** Bỏ nó làm sai số tăng 37 % (1 ngày) và 79 % (2 ngày). Không có nó, riêng đặc trưng thua xa (−67 %, −113 %).
- **r trễ: liên hệ mạnh nhất sau một ngày rồi yếu dần.**
  - Trong giai đoạn: H₂ content +0,57 ở khoảng cách 1 ngày → +0,29 ở 5 ngày; COD removal +0,43 → −0,05; sugar removal −0,38 → −0,14.
  - Chính HPR: +0,79 ở 1 ngày. Đặc trưng thêm được ít vì HPR đã chứa thông tin của chúng.
- **Trọng số (trước 1 ngày).** H₂ content (t) +0,23 và (t−2) +0,41, COD removal (t) +0,21 và sugar removal (t) +0,21 L/L/d mỗi SD đẩy HPR lên. Quá khứ của chính HPR có trọng số âm: một ngày cao thường được nối tiếp bởi một ngày thấp hơn.
- **Cách đọc thực tế:** HPR thay đổi theo bậc giữa các giai đoạn vận hành. "Ngày mai = hôm nay" có sai số 0,56 L/L/d (10 % của trung bình 5,7 L/L/d), và đặc trưng hàng đầu không vượt được nó một cách tin cậy.

![S2 PTN: ngày nào của đặc trưng hàng đầu giúp dự báo MPR](results/ranked_forecast/lab_scale/2nd_stage/day_importance.png)

**MPR (S2 PTN): đặc trưng hôm qua là ngày mạnh nhất.**

- **Trước 1 ngày: ngày t−1 và t−2 thêm nhiều nhất** (+8 % mỗi ngày). Ngày t thêm +5 % và ngày t−3 thêm +4 %.
- **Trước 2 ngày: ngày t−3 thêm nhiều nhất** (+10 %, khoảng −1…+18 %). Đó là số đọc lấy 5 ngày trước ngày đích.
- **Quá khứ của chính MPR là đầu vào cần nhất.** Riêng nó đã vượt persistence (+4 %, khoảng +1…+8 %). Bỏ nó làm sai số tăng 11 % (1 ngày) và 17 % (2 ngày).
- **Gộp nhiều ngày không thêm gì.** Cùng một tín hiệu biến đổi chậm lặp lại qua các ngày liên tiếp, nên mô hình đầy đủ không hơn persistence (−2 %).
- **Xếp hạng GRA để kiểm tra (COD removal, pH, ΔH₂, ΔCH₄, ΔpH1).**
  - Đặc trưng hôm qua (ngày t−1) cho **+14,5 % ở 1 ngày (khoảng 95 % +5,5…+21,6 %), mức lợi duy nhất có ý nghĩa rõ**.
  - Ở 2 ngày: các ngày t…t−1 +20 % (−5…+37 %); riêng ngày t−3 +9 % (+1…+15 %).
  - Tập GRA giữ pH và COD removal ở đầu; tập SHAP bắt đầu bằng ORP.
- **r trễ cho biết mỗi đặc trưng tác động nhanh đến đâu:**

| Đặc trưng (S2 PTN) | r trong giai đoạn, cách 1 ngày | 2 ngày | 3 ngày | 5 ngày | Tác động |
|---|---:|---:|---:|---:|---|
| ORP | −0,39 | −0,22 | −0,22 | −0,34 | nhanh, mạnh nhất ngày hôm sau |
| pH | +0,34 | +0,16 | +0,15 | +0,23 | nhanh, yếu đi sau 1 ngày |
| COD removal | +0,28 | +0,33 | **+0,39** | +0,31 | trễ, đỉnh ở 3 ngày |
| Chính MPR | +0,57 | +0,52 | +0,48 | +0,45 | bền |

  ORP và pH tác động ngày hôm sau (bể khử mạnh, gần trung tính cho nhiều CH₄ hơn). COD removal tác động trễ 2–3 ngày, đúng như mong đợi với quá trình phân hủy tải hữu cơ và với phép phân tích làm khoảng 2 ngày một lần.

![S2 PTN: r trễ của đặc trưng hàng đầu với MPR](results/ranked_forecast/lab_scale/2nd_stage/lagged_correlation.png)

![S1 PTN: trọng số Ridge của từng đặc trưng hàng đầu ở từng ngày](results/ranked_forecast/lab_scale/1st_stage/day_weights.png)

**Quy mô pilot.** Trên 16 / 15 dự báo trượt, không gì vượt persistence một cách nhất quán. Vài giá trị dương đổi dấu giữa các ngày kề nhau:
- HPR: ngày t−2 ở 2 ngày +13 %, nhưng −84 % ở 1 ngày.
- MPR: chỉ đầu ra của chính nó ở 2 ngày +11 %.
Với 29 ngày, lần chạy pilot không thể cho thấy ngày nào quan trọng.

**Kiểm tra xếp hạng.** Top 5 theo GRA và theo SHAP thống nhất rằng với MPR, các ngày t−1 đến t−3 giúp nhiều hơn ngày t (`ranking_comparison.csv`).

**Trả lời.**
- **Dùng các đặc trưng xếp hạng cao để dự báo 1–2 ngày chỉ hiệu quả khi đi cùng giá trị gần đây của chính đầu ra.**
- **MPR:** ngày mạnh là **hôm qua (t−1)** cho MPR ngày mai. Với 5 đặc trưng GRA đầu, mức lợi là +14,5 % và có ý nghĩa; với 5 đặc trưng SHAP đầu là +8 %. Cho ngày kia, số đọc 3 ngày trước (t−3) giúp nhiều nhất.
  - ORP và pH tác động trong 1 ngày, COD removal sau 2–3 ngày.
  - Nhìn chung, **đặc trưng đo 2–4 ngày trước ngày đích** mang tín hiệu.
- **HPR:** không ngày nào trước đó thêm được một cách tin cậy. Đặc trưng hôm qua giúp nhiều nhất (+4 %), nằm trong nhiễu. Dự báo về cơ bản là "ngày mai = hôm nay".
- **Phần lớn dự báo đến từ chính đầu ra.** HPR hoặc MPR hôm qua nặng ký hơn bất kỳ đặc trưng đơn lẻ nào.
- **Cách dùng đề xuất:** dự báo MPR từ 3 ngày gần nhất của nó + pH, COD removal và ORP của hôm qua. Dự báo HPR bằng persistence.

# 7. Q3: Đặc trưng và đầu ra giai đoạn 1 có dự đoán được đầu ra giai đoạn 2 không?

## 7.1 Quan hệ trực tiếp theo ngày

**Bảng 7.** Pearson r của tín hiệu giai đoạn 1 ngày *t* − trễ với MPR ngày *t* (`results/cross_stage/<scale>/cross_stage_correlation.csv`).

| Tín hiệu S1 (PTN) | trễ 0 | trễ 1 | trễ 2 | trễ 3 |
|---|---:|---:|---:|---:|
| S1 H₂ content | −0,53 | −0,56 | −0,61 | −0,65 |
| S1 pH | −0,43 | −0,43 | −0,46 | −0,43 |
| S1 HPR (đầu ra) | −0,40 | −0,38 | −0,41 | −0,44 |
| S1 COD removal | −0,39 | −0,34 | −0,31 | −0,31 |
| S1 Sugar removal | −0,32 | −0,26 | −0,17 | −0,09 |
| Các đặc trưng Δ S1 | \|r\| ≤ 0,14 | | | |

![Tín hiệu S1 và MPR theo độ trễ, PTN](results/cross_stage/lab_scale/cross_stage_correlation.png)

Xét cả lần chạy, **mọi** tín hiệu S1 mạnh đều có quan hệ **âm** với MPR. Sau những ngày giai đoạn 1 sinh nhiều H₂ (tỷ lệ H₂ cao, HPR cao, chuyển hóa cao), giai đoạn 2 sinh ít CH₄ hơn. Các tương quan cả lần chạy này trộn lẫn khác biệt *giữa* các giai đoạn vận hành với biến động ngày-qua-ngày *trong* giai đoạn. §7.4 tách hai phần và cho thấy dấu âm chỉ thuộc phần giữa các giai đoạn.

Ở pilot, H₂ content S1 cũng âm (r = −0,76 ở trễ 0). ORP S1 dương (+0,58 ở trễ 0), do vài ngày có ORP cao bất thường (tới −98 mV); ở trễ 1 nó ≈ 0.

## 7.2 Năm mô hình, cùng ngày và có độ trễ

**Bảng 8.** R² tốt nhất của năm mô hình cho MPR (`cross_stage_scores.csv`).

| PTN: tập đầu vào | trễ 0 xáo trộn | trễ 0 theo thời gian | trễ 1 theo thời gian | trễ 2 theo thời gian | trễ 3 theo thời gian |
|---|---:|---:|---:|---:|---:|
| Chỉ S1 HPR | 0,35 (SVM) | −1,08 | −1,02 | −0,95 | −0,88 |
| S1 features | 0,72 (RF) | −0,47 | −0,67 | −0,78 | −0,83 |
| **S1 features + HPR** | **0,74 (RF)** | **−0,37** | −0,57 | −0,71 | −0,84 |
| S2 features (tham chiếu) | 0,79 (KNN) | **0,53** (RF) | 0,56 | 0,50 | 0,46 |
| S2 + S1 | 0,77 (RF) | 0,27 | 0,40 | 0,31 | 0,30 |

| Pilot: tập đầu vào | trễ 0 xáo trộn | trễ 0 theo thời gian | trễ 1 xáo trộn | trễ 1 theo thời gian |
|---|---:|---:|---:|---:|
| Chỉ S1 HPR | −0,31 | −0,48 | 0,06 | −0,34 |
| S1 features + HPR | 0,52 (RF) | 0,12 | 0,50 | 0,15 |
| S2 features (tham chiếu) | 0,48 (SVM) | 0,22 | 0,52 | 0,15 |

![R² theo độ trễ, PTN](results/cross_stage/lab_scale/cross_stage_r2_by_lag.png)

![R² theo độ trễ, pilot](results/cross_stage/pilot_scale/cross_stage_r2_by_lag.png)

**SHAP của S1 → MPR cùng ngày (PTN, RF):**

| Đầu vào S1 | Tỷ lệ SHAP | Tác động thấp → cao (L/L/d MPR) |
|---|---:|---:|
| S1 H₂ content | 36 % | −0,33 |
| S1 Sugar removal | 26 % | −0,32 |
| S1 CO₂ content | 16 % | −0,13 |
| S1 HPR | 7 % | −0,02 |
| S1 COD removal | 6 % | −0,02 |

![SHAP, đầu vào S1 → MPR, PTN](results/cross_stage/lab_scale/cross_stage_shap.png)

**Đọc kết quả.**

1. **CV xáo trộn trông hứa hẹn.** Đặc trưng S1 + HPR giải thích 74 % phương sai MPR khi các ngày bị xáo trộn.
2. **CV theo thời gian cho thấy quan hệ không chuyển giao được.** Dự đoán một khối ngày sau từ các ngày trước cho R² −0,37 đến −0,84, tệ hơn việc dự đoán bằng trung bình. Cả hai giai đoạn cùng đi theo một chuỗi giai đoạn vận hành. Mô hình xáo trộn học được "ngày này thuộc giai đoạn nào" từ S1, nhưng ánh xạ S1 → S2 thay đổi theo từng giai đoạn, nên thất bại với giai đoạn mới.
3. **S1 không thêm gì ngoài đặc trưng riêng của S2.** S2 + S1 theo thời gian (0,27) kém hơn S2 một mình (0,53).
4. **Chỉ HPR thì yếu** (xáo trộn 0,35, theo thời gian ≈ −1).
5. **Pilot:** đặc trưng S1 giải thích MPR ngang đặc trưng S2 (xáo trộn 0,52 so với 0,48; theo thời gian 0,12 so với 0,22). Cả hai đều không tin cậy trên 29 ngày.

## 7.3 Dự báo ngày hôm sau bằng mô hình chuỗi thời gian

**Bảng 9.** Mô hình tốt nhất mỗi cấu hình, chọn bằng kiểm định tiến (45 ngày), chấm một lần trên ngày kiểm tra 66–80 (`selected_models.csv`, `model_test_metrics.csv`).

| Cấu hình | Mô hình | Lịch sử *h* | Trễ *d* | Số đầu vào | MSE kiểm định | MSE kiểm tra | MAE kiểm tra | R² kiểm tra | Kỹ năng so với persistence |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **S1: chỉ HPR** | Ridge | 3 | 2 | 3 | 0,1826 | 0,1336 | 0,351 | −6,91 | −638 % |
| **S1: chỉ đặc trưng** | Ridge | 2 | 3 | 30 | 0,0791 | 0,5893 | 0,648 | −33,9 | −3158 % |
| **S1: đặc trưng + HPR** | Ridge | 3 | 2 | 48 | 0,0650 | 0,7856 | 0,762 | −45,5 | −4243 % |
| **Persistence** (được chọn) | — | 1 | — | 1 | **0,0133** | 0,0181 | 0,114 | −0,07 | 0 |
| Lịch sử MPR | Ridge | 3 | — | 3 | 0,0681 | 0,0164 | 0,103 | 0,03 | +9 % |
| Giai đoạn 2 | Ridge | 3 | — | 39 | 0,0871 | 0,0246 | 0,121 | −0,46 | −36 % |
| **Giai đoạn 2 + HPR** | Ridge | 3 | 3 | 42 | 0,0804 | **0,0148** | **0,102** | **0,12** | **+18 %** |
| Giai đoạn 2 + Quá trình | Ridge | 3 | 2 | 84 | 0,0686 | 0,1520 | 0,346 | −7,99 | −740 % |
| Giai đoạn 2 + Cả hai | Ridge | 3 | 2 | 87 | 0,0609 | 0,1596 | 0,354 | −8,45 | −782 % |
| S1 + S2 chọn lọc (S2 ORP, S2 H₂ content) | Ridge | 2 | 2 | 6 | 0,0674 | 0,0167 | 0,105 | 0,01 | +8 % |

Dự báo chỉ từ S1 bằng RF và XGBoost cũng kém (R² kiểm tra −16,4 đến −31,1). Ở mọi cấu hình có dữ liệu giai đoạn 2, RF và XGBoost kém hơn Ridge trên ngày kiểm tra (MSE 0,050–0,105 so với 0,015–0,160). Dự đoán của chúng không thể ra ngoài khoảng các ngày huấn luyện, trong khi MPR giai đoạn kiểm tra cao nhất của cả lần chạy.

![MSE kiểm tra theo cấu hình](results/coupled_timeseries/lab_scale/test_mse_comparison.png)

![Dự báo với đầu vào giai đoạn 2 và thượng nguồn](results/coupled_timeseries/lab_scale/timeline_stage2_both.png)

**Mô hình đã học được gì.** Hệ số Ridge trên đầu vào đã chuẩn hóa, tính bằng L/L/d MPR ngày mai khi đầu vào tăng 1 độ lệch chuẩn. Hệ số chặn là trung bình giai đoạn phát triển, 0,734 L/L/d.

| Mô hình | Các hệ số lớn nhất |
|---|---|
| Lịch sử MPR (3 đầu vào) | MPR(*t*) +0,118, MPR(*t* − 1) +0,093, MPR(*t* − 2) +0,050 |
| Giai đoạn 2 + HPR (42 đầu vào) | MPR(*t* − 1) +0,059, MPR(*t*) +0,056, MPR(*t* − 2) +0,034, S2 sugar removal(*t* − 2) −0,028, S2 pH(*t*) +0,026, **HPR(*t* − 4) −0,025, HPR(*t* − 3) −0,025** |
| S1 + S2 chọn lọc (6 đầu vào) | MPR(*t*) +0,108, MPR(*t* − 1) +0,090, S2 ORP(*t*) −0,044, S2 ORP(*t* − 1) −0,031, S2 H₂ content(*t*) −0,031 |
| S1: chỉ HPR (3 đầu vào) | HPR(*t* − 4) −0,047, HPR(*t* − 3) −0,021, HPR(*t* − 2) −0,004 |

**Đọc các hệ số.**

- Mọi mô hình trước hết dựa vào quá khứ gần của chính MPR: sản lượng metan có tính duy trì.
- Trong mô hình tốt nhất (giai đoạn 2 + HPR), HPR thượng nguồn có trọng số **âm** ở 3–4 ngày: sinh nhiều H₂ ở giai đoạn 1 được theo sau bởi CH₄ thấp hơn một chút 3–4 ngày sau. Trọng số này khớp với chiều giữa các giai đoạn ở §7.1. §7.4.5 cho thấy trong một giai đoạn vận hành, độ dẫn là dương và tác động trong vòng 1 ngày. Trọng số âm giúp ích trên các ngày kiểm tra vì cả 15 ngày đều nằm trong một chế độ, nơi HPR đã sụp đổ và MPR cao.
- ORP có hệ số âm: bể khử hơn hôm nay cho nhiều CH₄ hơn ngày mai, giống Q2.

**Giá trị của thông tin thượng nguồn** (lợi ích MSE kiểm tra so với giai đoạn 2, khoảng bootstrap khối 95 %):

| Cấu hình | Lợi ích (L/L/d)² | Khoảng 95 % |
|---|---:|---|
| S1: chỉ HPR | −0,109 | −0,130 đến −0,071 |
| S1: chỉ đặc trưng | −0,565 | −0,966 đến −0,192 |
| S1: đặc trưng + HPR | −0,761 | −1,248 đến −0,269 |
| **Giai đoạn 2 + HPR** | **+0,0098** | **+0,0071 đến +0,0155** |
| Giai đoạn 2 + Quá trình | −0,127 | −0,207 đến −0,052 |

![Lợi ích thượng nguồn](results/coupled_timeseries/lab_scale/upstream_benefit_uncertainty.png)

![Sai số kiểm định theo độ trễ](results/coupled_timeseries/lab_scale/delay_validation_mse.png)

**Vì sao dự báo từ S1 thất bại trên ngày kiểm tra.** Trong ngày 66–80 (sự cố cấp liệu, rồi pH 5,5), sugar removal và HPR giai đoạn 1 sụp đổ, trong khi MPR đạt mức cao nhất. Đường chưa chuyển hóa đã sang giai đoạn 2. Mô hình học quan hệ của giai đoạn phát triển và ngoại suy nó vào một chế độ chưa từng thấy.

## 7.4 Liên kết là thật, hay chỉ là lịch vận hành chung?

Hai bể đi qua cùng bảy giai đoạn vận hành (PTN) hoặc ba (pilot). Bất kỳ tín hiệu nào cho biết *một ngày thuộc giai đoạn nào* cũng sẽ "dự đoán" được MPR, dù giai đoạn 1 có ảnh hưởng tới giai đoạn 2 hay không. Sáu phép kiểm tra tách hai cách giải thích này ([cross_stage_tests.py](hydrogen_gra/cross_stage_tests.py), tệp trong `results/cross_stage/<scale>/`).

### 7.4.1 Giai đoạn vận hành chi phối MPR, và dấu đảo ngược bên trong mỗi giai đoạn

**Riêng các giai đoạn vận hành giải thích 78 % phương sai MPR ở PTN** (η², 58 % ở pilot). Vì vậy tương quan cả lần chạy giữa một tín hiệu S1 và MPR chủ yếu là tương quan giữa *các giá trị trung bình giai đoạn*. Trừ trung bình của mỗi giai đoạn sẽ để lại quan hệ ngày-qua-ngày bên trong giai đoạn.

**Bảng 10.** Pearson r với MPR ngày *t*, PTN: cả lần chạy, trong giai đoạn (đã trừ trung bình giai đoạn), và giữa bảy trung bình giai đoạn (`period_decomposition.csv`).

| Tín hiệu S1 | Cả lần chạy, trễ 0 | Trong giai đoạn, trễ 0 | Giữa giai đoạn, trễ 0 | Cả lần chạy, trễ 2 | Trong giai đoạn, trễ 2 | Giữa giai đoạn, trễ 2 |
|---|---:|---:|---:|---:|---:|---:|
| S1 H₂ content | −0,53 | **+0,37** | −0,76 | −0,61 | **+0,49** | −0,86 |
| S1 HPR | −0,40 | **+0,16** | −0,75 | −0,41 | **+0,42** | −0,65 |
| S1 COD removal | −0,39 | +0,08 | −0,65 | −0,31 | **+0,36** | −0,63 |
| S1 pH | −0,43 | −0,02 | −0,48 | −0,46 | −0,31 | −0,54 |
| S1 Sugar removal | −0,32 | −0,30 | −0,41 | −0,17 | −0,17 | −0,12 |
| S1 CO₂ content | −0,07 | **−0,50** | +0,12 | 0,00 | −0,33 | −0,08 |

**Theo từng giai đoạn** (`period_relation.csv`), HPR S1 và MPR cùng ngày tương quan dương ở **6 trên 7 giai đoạn PTN**: 20 % rỉ đường r = +0,75 (17 ngày), 40 % +0,49, 60 % ở pH ≈ 6 +0,31, 60 % ở pH 5,5 +0,68, HRT S2 144 h +0,46, sự cố cấp liệu +0,96 (3 ngày). Chỉ giai đoạn khởi động là âm (−0,62). Đường hồi quy cả lần chạy vẫn âm (r = −0,40).

![HPR và H₂ content S1 so với MPR, theo giai đoạn vận hành (PTN)](results/cross_stage/lab_scale/period_relation.png)

![Tương quan cả lần chạy và trong giai đoạn của mọi tín hiệu S1 (PTN)](results/cross_stage/lab_scale/period_decomposition.png)

**Diễn giải.** Đây là một **nghịch lý Simpson**. Quan hệ âm ở §7.1 chỉ đúng *giữa* các điều kiện vận hành:
- giai đoạn khởi động và giai đoạn HRT S2 144 h có tỷ lệ H₂ S1 cao và MPR thấp, vì chính giai đoạn 2 còn non hoặc đang bị thay đổi;
- giai đoạn pH S1 5,5 có đầu ra S1 thấp và MPR cao nhất.

*Bên trong* một điều kiện, hai giai đoạn **biến động cùng chiều**: ngày có nhiều H₂ hơn ở giai đoạn 1 đi kèm nhiều CH₄ hơn ở giai đoạn 2, kể cả 1–3 ngày sau.

### 7.4.2 Kiểm tra giả dược: R² xáo trộn 0,74 không gắn với từng ngày cụ thể

RF với S1 features + HPR được khớp lại sau khi các dòng S1 bị **dịch vòng 7 ngày trở lên**. Phép dịch giữ xu hướng và tự tương quan của từng chuỗi nhưng ghép mỗi ngày MPR với sai ngày S1 (`placebo_shift.csv`).

| PTN, MPR cùng ngày (CV xáo trộn 5-fold, RF) | R² |
|---|---:|
| S1 features + HPR, đúng ngày | **0,76** |
| Chỉ nhãn giai đoạn vận hành | 0,74 |
| Chỉ số thứ tự ngày | 0,87 |
| Dòng S1 dịch ≥ 7 ngày: trung bình 33 phép dịch (phân vị 95) | 0,60 (0,78) |
| Xác suất một phép dịch đạt bằng cách ghép đúng | p = 0,12 |

![Kiểm tra giả dược cho R² CV xáo trộn (PTN)](results/cross_stage/lab_scale/placebo_shift.png)

**Diễn giải.** Chỉ nhãn giai đoạn hoặc ngày lịch đã cho kết quả bằng hoặc tốt hơn giai đoạn 1, và dữ liệu S1 lệch ngày cũng gần như vậy. Vì thế 0,74 ở §7.2 đo việc **"giai đoạn 1 cho mô hình biết một ngày nằm ở đâu trong lần chạy"**, không phải tín hiệu S1 → S2 theo từng ngày. Ở pilot, cách ghép đúng cao hơn rõ trung bình khi dịch (0,54 so với 0,11; phân vị 95 là 0,31; p = 0,06; 16 phép dịch), nên liên kết cùng ngày ở pilot không chỉ là thời điểm, nhưng chỉ dựa trên 29 ngày.

### 7.4.3 Một giai đoạn mà mô hình chưa thấy

Lần lượt giữ lại từng giai đoạn vận hành. Mô hình được huấn luyện trên các giai đoạn còn lại và dự đoán MPR của giai đoạn bị giữ lại (`period_holdout.csv`). Đây là phép kiểm tra trung thực cho câu hỏi "quan hệ có chuyển sang được điều kiện mới không?".

**Bảng 11.** R² khi bỏ một giai đoạn (gộp mọi ngày bị giữ lại) và MAE theo giai đoạn bị giữ lại, PTN.

| Tập đầu vào (mô hình tốt nhất) | R² gộp | 0 % | HRT 144 h | 20 % | 40 % | 60 % pH 6 | Sự cố | 60 % pH 5,5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Trung bình các giai đoạn khác | −0,24 | 0,43 | 0,65 | 0,14 | 0,16 | 0,15 | 0,27 | 0,47 |
| S1 HPR (Ridge) | −0,20 | 0,39 | 0,55 | 0,20 | 0,18 | 0,28 | 0,14 | 0,40 |
| **S1 features + HPR (Ridge)** | **+0,27** | 0,37 | 0,43 | **0,10** | 0,15 | 0,15 | 0,11 | 0,30 |
| S2 features (RF) | **+0,62** | 0,14 | 0,32 | 0,16 | 0,10 | 0,10 | 0,09 | 0,20 |
| S2 + S1 (RF) | +0,62 | 0,15 | 0,31 | 0,14 | 0,10 | 0,09 | 0,07 | 0,23 |

![MAE khi bỏ một giai đoạn (PTN)](results/cross_stage/lab_scale/period_holdout.png)

**Diễn giải.**
- Đặc trưng S1 **chuyển được một phần** sang điều kiện mới (R² +0,27 so với −0,24 của mốc trung bình giai đoạn). Chúng tốt nhất ở giai đoạn 20 % rỉ đường.
- Chúng thất bại ở chỗ **giai đoạn 2 tự thay đổi**: khởi động và giai đoạn HRT 144 h, điều giai đoạn 1 không thể thấy. Chúng cũng thất bại ở pH 5,5, chế độ chưa từng gặp khi huấn luyện.
- Đặc trưng riêng của S2 tốt hơn nhiều (+0,62), và thêm S1 vào không cải thiện R² gộp (+0,62).
- Riêng HPR không mang thông tin chuyển được (−0,20).

### 7.4.4 Bên trong một giai đoạn vận hành, giai đoạn 1 có mang thông tin

Sau khi trừ trung bình giai đoạn khỏi mọi biến, mô hình chỉ còn phải giải thích **độ lệch ngày-qua-ngày** của MPR so với trung bình giai đoạn. Giả dược xoay vòng các dòng S1 bên trong mỗi giai đoạn (200 lần) (`within_period.csv`).

**Bảng 12.** R² CV (Ridge, α = 10, 5 × 5-fold) của độ lệch MPR khỏi trung bình giai đoạn, PTN; phân vị 95 của giả dược cho S1 features + HPR trong ngoặc.

| Tập đầu vào | Trễ 0 | Trễ 1 | Trễ 2 | Trễ 3 |
|---|---:|---:|---:|---:|
| S1 HPR | −0,04 | 0,09 | 0,10 | 0,02 |
| **S1 features + HPR** | **0,32** (0,11), p = 0,005 | 0,27 (0,10), p = 0,005 | 0,29 (0,11), p = 0,005 | 0,17 (0,06), p = 0,02 |
| S2 features | 0,29 | 0,25 | 0,07 | 0,14 |
| **S2 + S1** | 0,30 | **0,57** | **0,37** | 0,16 |

![R² trong giai đoạn theo độ trễ (PTN)](results/cross_stage/lab_scale/within_period_r2.png)

**Tín hiệu S1 nào mang thông tin** (Ridge, trễ 0, L/L/d trên 1 SD, `within_period_coefficients.csv`):
- S1 CO₂ content −0,083 (r trong giai đoạn −0,50);
- S1 sugar removal −0,038 (r −0,30);
- S1 pH −0,036;
- S1 HPR −0,025 (r +0,16) và S1 H₂ content +0,022 (r +0,37).

H₂ và CO₂ cùng chia nhau khí sinh học S1, nên tỷ lệ CO₂ thấp hơn chính là tỷ lệ H₂ cao hơn: cả hai đều phản ánh "**tỷ lệ H₂/CO₂ trong khí S1**".

**Diễn giải.**
- Trong một điều kiện ổn định, đặc trưng S1 giải thích khoảng **30 % biến động MPR ngày-qua-ngày**, ngang với đặc trưng riêng của S2. Mức này cao hơn rõ giả dược.
- Dữ liệu S1 từ **1–2 ngày trước bổ sung cho đặc trưng riêng của S2**: R² 0,25 → 0,57 ở trễ 1 và 0,07 → 0,37 ở trễ 2. Cùng ngày thì không thêm gì (0,29 → 0,30).
- Đây là thông tin S1 → S2 mà phân tích cả lần chạy đã che khuất. Nó là tín hiệu **tầm ngắn, trong cùng điều kiện**.

### 7.4.5 Giai đoạn 1 có đi trước giai đoạn 2 không? Kiểm tra kiểu Granger với đối chứng âm

Hồi quy lồng nhau, PTN, 76–77 ngày: MPR ngày hôm sau MPR(*t* + 1) theo MPR(*t*), MPR(*t* − 1), cộng một tín hiệu S1 lấy *L* = 1–5 ngày trước ngày mục tiêu. Kiểm định F hỏi thành phần S1 có thêm được gì không. Phép kiểm tra chạy có và không có biến giả cho giai đoạn vận hành.

- Giá trị p được hiệu chỉnh Holm trên năm độ dẫn.
- **Chiều ngược** (MPR → HPR ngày hôm sau) là đối chứng âm. Giai đoạn 2 không thể tác động lên giai đoạn 1 trong quá trình nối tiếp một chiều, nên kết quả ngược "có ý nghĩa" sẽ cho thấy phép kiểm tra đang bắt các yếu tố chung (`granger_tests.csv`).

**Bảng 13.** Kiểm tra kiểu Granger, PTN (hệ số tính bằng L/L/d MPR ngày hôm sau trên 1 SD của biến dẫn).

| Biến dẫn → mục tiêu | Biến giả giai đoạn | Độ dẫn mạnh nhất | Hệ số | ΔR² | p | p (Holm) |
|---|---|---:|---:|---:|---:|---:|
| S1 H₂ content → MPR | không | 4 ngày | −0,061 | 0,021 | 0,0009 | **0,004** |
| S1 H₂ content → MPR | có | 2 ngày | **+0,078** | 0,009 | 0,014 | 0,071 |
| S1 HPR → MPR | không | 3 ngày | −0,030 | 0,007 | 0,054 | 0,27 |
| **S1 HPR → MPR** | **có** | **1 ngày** | **+0,059** | 0,011 | 0,005 | **0,026** |
| MPR → S1 HPR (đối chứng) | không | 2 ngày | −0,31 L/L/d HPR | 0,008 | 0,057 | 0,29 |
| MPR → S1 HPR (đối chứng) | có | 2 ngày | −0,41 L/L/d HPR | 0,005 | 0,094 | 0,47 |

![Kiểm tra kiểu Granger (PTN)](results/cross_stage/lab_scale/granger_tests.png)

**Diễn giải.**
- **Không** hiệu chỉnh giai đoạn, H₂ content S1 "dẫn trước" MPR theo chiều âm ở mọi độ dẫn (Holm p ≤ 0,023). Khi có biến giả giai đoạn, tín hiệu này chuyển sang **dương** và không còn có ý nghĩa sau Holm. Vậy độ dẫn âm lại chính là hiệu ứng giai đoạn.
- **Có** hiệu chỉnh giai đoạn, **HPR S1 dẫn trước MPR 1 ngày, theo chiều dương** (+0,059 L/L/d trên 1 SD HPR, khoảng +0,019 L/L/d MPR cho mỗi 1 L/L/d HPR; Holm p = 0,026). Tác động nhỏ: nó chỉ thêm 1,1 % phương sai giải thích so với quá khứ riêng của MPR.
- Đối chứng âm không có ý nghĩa (Holm p ≥ 0,29), nên kết quả chiều xuôi không chỉ là xu hướng trôi chung.
- **Pilot:** không phép kiểm tra kiểu Granger nào có ý nghĩa sau Holm (Holm p thấp nhất 0,12; 24–27 ngày).

**Liên hệ với dự báo (§7.3).** Dự báo được chọn "Giai đoạn 2 + HPR" gán cho HPR trọng số *âm* ở 3–4 ngày. Cả 15 ngày kiểm tra đều nằm trong chế độ sự cố cấp liệu và pH 5,5, nơi HPR thấp trùng với MPR cao. Dự báo cải thiện 9 trên 15 ngày, nhưng chỉ 15 % phần lợi rơi vào ba ngày sự cố. Trọng số âm vì thế mã hóa **sự chuyển giữa các giai đoạn** đã chi phối cửa sổ kiểm tra. Nó không phải cơ chế trong giai đoạn, vốn dương và tác động trong vòng 1 ngày.

### 7.4.6 Quy mô pilot

- Giai đoạn giải thích 58 % phương sai MPR. Quan hệ của H₂ content S1 vẫn âm trong giai đoạn (r −0,55 ở trễ 0), khác với PTN.
- **Chỉ cùng ngày.** Trong giai đoạn, đặc trưng S1 giải thích 44 % MPR ngày-qua-ngày (giả dược p = 0,005), dẫn đầu là ORP và ΔORP S1 (r +0,67, +0,62) và H₂ content (−0,55). Ở trễ 1–3 chúng không giải thích được gì (R² < 0).
- Bỏ một giai đoạn: S2 + S1 (Ridge) R² +0,44 so với S2 features +0,16. Tín hiệu S1 *cùng ngày* thêm thông tin ở pilot, nhưng không dẫn trước MPR.
- Với 29 ngày và 3 giai đoạn, đây chỉ là dấu hiệu.

## 7.5 Thứ chuyển từ giai đoạn 1 sang giai đoạn 2: cơ chất và năng lượng

**Bảng 14.** Trung bình theo giai đoạn, PTN: đầu ra, thứ giai đoạn 1 chuyển đi (phân tích đầu ra, chỉ ngày có đo), và năng lượng (LHV 10,8 kJ/L H₂ và 35,8 kJ/L CH₄, thể tích khí lấy như ghi nhận; 2 L + 2 L) (`energy_by_period.csv`).

| Giai đoạn | HPR | MPR | Đường đầu ra S1 (g/L) | COD đầu ra S1 (g/L) | COD removal S2 (%) | Năng lượng (kJ trên L bể mỗi ngày) | Phần năng lượng từ H₂ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Khởi động, 0 % rỉ đường | 6,74 | 0,49 | 2,93 | 25,2 | 39 | 45 | 81 % |
| HRT S2 144 h | 8,98 | 0,22 | 2,57 | 19,4 | 24 | 52 | 92 % |
| 20 % rỉ đường | 6,02 | 0,78 | 0,62 | 20,1 | 48 | 47 | 70 % |
| 40 % rỉ đường | 6,66 | 0,93 | 0,99 | 20,1 | 65 | 53 | 68 % |
| **60 % rỉ đường, pH S1 ≈ 6** | **8,64** | 0,92 | 0,82 | 20,1 | 70 | **63** | 74 % |
| Sự cố cấp liệu | 2,06 | 1,07 | 2,15 | 19,8 | 76 | 30 | 37 % |
| 60 % rỉ đường, pH S1 5,5 | 1,52 | **1,21** | **4,00** | 22,1 | **86** | 30 | 28 % |

![Năng lượng từ cả hai giai đoạn theo giai đoạn vận hành (PTN)](results/cross_stage/lab_scale/energy_by_period.png)

**Diễn giải.**
- **Sự đánh đổi giữa các giai đoạn là có thật, nhưng lệch hẳn về một phía.** Từ pH ≈ 6 sang pH 5,5 ở 60 % rỉ đường:
  - giai đoạn 1 chuyển đi **lượng đường gấp năm lần** (0,82 → 4,00 g/L);
  - giai đoạn 2 loại bỏ nhiều COD hơn (70 → 86 %) và sinh thêm 31 % CH₄ (0,92 → 1,21 L/L/d).
- Về năng lượng, giai đoạn 1 mất 154 kJ/d H₂ còn giai đoạn 2 chỉ thêm 21 kJ/d CH₄. **Giai đoạn 2 chỉ bù lại 13 % năng lượng đã mất**, và năng lượng của cả quá trình **giảm một nửa** (63 → 30 kJ/L/d).
- Ở PTN, H₂ mang 68–92 % năng lượng khi vận hành bình thường. Ở pilot (60 L + 550 L), CH₄ mang 77–90 % (15 → 28 kJ/L/d trong lần chạy), nên cân bằng giữa hai giai đoạn phụ thuộc quy mô.
- Chỉ quan sát được một lần đánh đổi giữa các giai đoạn (một lần đổi pH, trùng với sự cố cấp liệu). Nó phù hợp với việc cơ chất được chuyển sang, nhưng chỉ là một sự kiện.

## 7.6 Cách báo cáo quan hệ và dự đoán đầu ra giai đoạn 2

§7.1–7.5 hỏi *giai đoạn 1* có dự đoán được giai đoạn 2 không. Mục này hỏi câu hỏi thực tế: **với mọi thứ đã đo, MPR liên quan tới gì, và cách tốt nhất để dự đoán nó là gì?** ([stage2_prediction.py](hydrogen_gra/stage2_prediction.py), tệp trong `results/stage2_prediction/<scale>/`.)

### 7.6.1 Quan hệ: MPR biến động cùng gì

Mọi tín hiệu giai đoạn 2 và mọi tín hiệu giai đoạn 1 (cùng ngày và 1 ngày trước, gồm cả thứ giai đoạn 1 chuyển đi: đường đầu ra và COD đầu ra) được tính tương quan với MPR. Chỉ dùng ngày có đo, không nội suy. Mỗi tín hiệu được tính tương quan trên cả lần chạy và trong từng giai đoạn vận hành (`mpr_relationship.csv`).

**Bảng 15.** Các tín hiệu liên quan tới MPR, PTN (Pearson r; ngày có đo).

| Tín hiệu | Ngày | Cả lần chạy | Trong giai đoạn | Cùng dấu? | Cách báo cáo |
|---|---:|---:|---:|:---:|---|
| COD removal S2 | 35 | **+0,89** | **+0,47** | có | Mạnh nhất và nhất quán, nhưng là tải đã chuyển hóa (một kết quả), phân tích ~2 ngày một lần |
| ORP S2 | 81 | **−0,73** | **−0,31** | có | Yếu tố/chỉ báo nhất quán: khử hơn → nhiều CH₄ hơn (§5) |
| pH S2 | 81 | **+0,65** | **+0,30** | có | Nhất quán: pH cao hơn (quá trình sinh metan được đệm) → nhiều CH₄ hơn |
| H₂ content S2 | 81 | −0,01 | +0,29 | không | Chỉ trong giai đoạn |
| CH₄ content, CO₂ content, sugar removal S2 | 35–81 | −0,27 đến −0,18 | −0,18 đến +0,04 | — | Yếu |
| H₂ content S1 (t − 1) | 80 | −0,55 | **+0,38** | **không** | Dấu đảo ngược: hiệu ứng giữa giai đoạn (§7.4) |
| HPR S1 (t − 1) | 80 | −0,37 | +0,26 | **không** | Dấu đảo ngược |
| CO₂ content S1 (t − 1) | 80 | −0,06 | **−0,46** | có | Tín hiệu trong giai đoạn |
| **Đường đầu ra S1 (t − 1)** | 34 | +0,06 | **+0,41** | có | Cơ chất chuyển sang hôm qua → nhiều CH₄ hôm nay, trong cùng điều kiện |
| pH S1, ORP S1, COD đầu ra S1 | 34–81 | −0,44 đến +0,31 | −0,16 đến +0,27 | lẫn | Yếu |

![MPR biến động cùng gì, cả lần chạy và trong giai đoạn (PTN)](results/stage2_prediction/lab_scale/mpr_relationship.png)

**Cách báo cáo quan hệ.**
- Báo cáo **hai hệ số tương quan cho mỗi tín hiệu**, cả lần chạy và trong giai đoạn vận hành, và **nêu rõ khi dấu đổi**. Chỉ tín hiệu cùng dấu ở cả hai mức mới đọc được như quan hệ ổn định.
- Ở PTN, các quan hệ ổn định của MPR đều là **tín hiệu giai đoạn 2**: COD removal (+), ORP (−), pH (+).
- **Mọi tín hiệu đầu ra giai đoạn 1 đều đảo dấu.** Không được báo cáo là "giai đoạn 1 làm giảm giai đoạn 2" mà không kèm kết quả trong giai đoạn.
- **Quan hệ giai đoạn 1 trực tiếp về mặt vật lý duy nhất** là đường đầu ra hôm qua (r trong giai đoạn = +0,41). Đường chưa chuyển hóa rời giai đoạn 1 nhiều hơn đi cùng CH₄ nhiều hơn ngày hôm sau.
- **Pilot:** pH S2 (+0,76 / +0,46) và CH₄ content S2 (+0,57 / +0,34) nhất quán. H₂ content S1 âm ở cả hai mức (−0,76 / −0,55), và COD đầu ra S1 dương ở cả hai (+0,59 / +0,53), trên 15–29 ngày.

### 7.6.2 Dự đoán: dự báo MPR trước 1–3 ngày theo gốc trượt

**Thiết kế.** Cuối mỗi ngày *t* từ ngày 30 trở đi (pilot: ngày 12), mọi mô hình được **khớp lại trên các ngày đã biết mục tiêu** và dự báo MPR ngày *t* + *H*, với *H* = 1, 2 và 3 ngày. Cách này cho 48–50 dự báo mỗi tầm trên ngày 31–80, qua năm giai đoạn vận hành. Trái lại, phép kiểm tra ở §7.3 chỉ gồm 15 ngày trong một chế độ.

Chỉ dùng **tín hiệu online đã biết vào ngày *t***: không phân tích PTN, không nội suy, không dùng gì từ tương lai. Các tập đầu vào là:

| Tập đầu vào | Đầu vào | Ý nghĩa |
|---|---|---|
| Persistence | MPR(*t*) | "ngày mai = hôm nay" |
| AR | MPR(*t*), MPR(*t* − 1), MPR(*t* − 2) | quá khứ gần của chính MPR |
| **AR + S2** | + pH, ORP, CH₄, H₂, CO₂ content S2 ngày *t* | các phép đo hằng ngày của chính giai đoạn 2 |
| AR + S1 | + HPR, H₂, CO₂, pH, ORP S1 ngày *t* và *t* − 1 | giai đoạn 1 như được đo |
| AR + S1 dev | + các tín hiệu đó dưới dạng độ lệch khỏi trung bình trượt 7 ngày trước | tín hiệu S1 trong giai đoạn ở §7.4.4, dạng nhân quả |
| AR + S2 + S1 dev; AR + S2 + S1 | cả hai | mọi tín hiệu online |

Mọi tập dùng Ridge (α = 10, đầu vào chuẩn hóa); AR + S2 được khớp thêm bằng Random Forest. Kỹ năng = 1 − MSE / MSE(persistence), kèm khoảng bootstrap khối trượt 95 % (khối 3 ngày, 1000 lần) (`forecast_skill.csv`).

**Bảng 16.** Kỹ năng so với persistence, PTN (48–50 dự báo trượt mỗi tầm).

| Tập đầu vào | Trước 1 ngày | Trước 2 ngày | Trước 3 ngày |
|---|---:|---:|---:|
| Persistence (MSE) | 0 (0,0161) | 0 (0,0202) | 0 (0,0222) |
| AR | +3 % | −14 % | −29 % |
| **AR + S2 (Ridge)** | **+16 %** [−15, +35] | **+21 %** [−28, +48] | **+10 %** [−29, +47] |
| AR + S2 (RF) | +6 % | −7 % | −25 % |
| AR + S1 | −1 % | −24 % | −65 % |
| AR + S1 dev | −3 % | −5 % | −32 % |
| AR + S2 + S1 dev | +8 % | +11 % | −8 % |
| AR + S2 + S1 | +11 % | +8 % | −33 % |

MAE ngày hôm sau của AR + S2: 0,093 L/L/d (persistence 0,095), R² 0,49 (persistence 0,39).

![Kỹ năng so với persistence theo tầm dự báo (PTN)](results/stage2_prediction/lab_scale/forecast_skill.png)

![Dự báo ngày hôm sau khớp lại hằng ngày, kèm khoảng 80 % (PTN)](results/stage2_prediction/lab_scale/forecast_timeline.png)

**Diễn giải.**
- **Biến dự đoán MPR tốt nhất là giá trị gần đây của chính MPR cộng các phép đo hằng ngày của giai đoạn 2.** Đây là tập duy nhất vượt persistence ở cả ba tầm.
- **Mức lợi chưa được chứng minh.** Mọi khoảng 95 % đều chứa 0, điều dễ hiểu với 50 dự báo. Theo giai đoạn, MAE ngày hôm sau chỉ thấp hơn rõ ở giai đoạn pH 5,5 (0,093 so với 0,120). Ở các giai đoạn khác nó xấp xỉ persistence (`forecast_period_errors.csv`).
- **Tín hiệu giai đoạn 1 không cải thiện dự báo nhân quả.** Điều này đúng với tín hiệu thô và với độ lệch khỏi trung bình trượt, và mức thiệt tăng theo tầm. Thông tin S1 trong giai đoạn ở §7.4.4 cần biết trung bình giai đoạn, điều một mô hình dự báo không biết trước.
- **Mô hình tuyến tính tốt hơn rừng ngẫu nhiên.** RF không ngoại suy được xu hướng MPR tăng ở giai đoạn cuối.
- **Bộ đầu vào này tốt hơn cấu hình "Giai đoạn 2" ở §7.3.** Cấu hình đó dùng 39 đầu vào có trễ, gồm cả phân tích PTN và thay đổi theo ngày, và đạt −36 % trên 15 ngày kiểm tra. Năm phép đo cùng ngày tốt hơn nhiều đầu vào có trễ.
- **Pilot:** không mô hình nào vượt persistence ở tầm 1–2 ngày (kỹ năng tốt nhất −44 % đến −76 %, 14–16 dự báo). Với 29 ngày, **persistence là biến dự đoán cho pilot**.

### 7.6.3 Phương trình dự đoán và độ bất định

Khớp lại trên toàn bộ 78 ngày PTN dùng được, mô hình ngày hôm sau là (`forecast_equation.csv`; pH theo đơn vị pH, ORP theo mV, tỷ lệ khí theo %):

> **MPR(*t* + 1) = −1,957 + 0,337·MPR(*t*) + 0,213·MPR(*t* − 1) + 0,139·MPR(*t* − 2) + 0,228·pH₂(*t*) − 0,0022·ORP₂(*t*) − 0,0075·CH₄₂(*t*) − 0,112·H₂,₂(*t*) − 0,0009·CO₂,₂(*t*)**

![Phương trình MPR ngày hôm sau, hệ số trên 1 ĐLC (PTN)](results/stage2_prediction/lab_scale/forecast_equation.png)

**Đọc phương trình** (trên 1 ĐLC của mỗi đầu vào, L/L/d MPR ngày mai):
- **Quá khứ của MPR:** +0,108 (*t*), +0,066 (*t* − 1), +0,042 (*t* − 2). Tổng trọng số thô là 0,69 < 1, nên MPR **có xu hướng quay về mức của nó** chứ không tiếp tục một bước nhảy.
- **pH S2 +0,050** (+0,23 L/L/d mỗi đơn vị pH) và **ORP S2 −0,044** (−0,022 L/L/d khi dương hơn 10 mV). Đây là cùng chiều với Q2 và Bảng 15: bể sinh metan được đệm tốt và khử tốt cho nhiều CH₄ hơn ngày mai.
- **Tỷ lệ khí:** nhỏ và âm (CH₄ −0,033, H₂ −0,022, CO₂ −0,004).

**Khoảng dự đoán.** Khoảng 80 % là dự báo ± phân vị 80 của các sai số tuyệt đối trước đó của chính mô hình. Độ phủ trên các ngày sau là 80 % (trước 1 ngày), 79 % (2 ngày) và 86 % (3 ngày), với độ rộng trung bình ±0,14, ±0,18 và ±0,21 L/L/d (`forecast_intervals.csv`). Vì vậy khoảng này **trung thực**. Ở tầm 1 ngày, nửa độ rộng khoảng ±14 % MPR trung bình trên các ngày dự báo (1,01 L/L/d).

**Cách dự đoán đầu ra giai đoạn 2 trong thực tế.**
1. Mỗi ngày, ghi MPR, pH S2, ORP S2 và tỷ lệ khí S2 (đều đo hằng ngày).
2. Dự báo MPR ngày mai bằng phương trình trên. Khớp lại trên mọi ngày đã có sau mỗi ngày mới, như trong đánh giá trượt.
3. Báo cáo dự báo kèm khoảng 80 %. Coi MPR đo được nằm ngoài khoảng là cảnh báo.
4. Sau một thay đổi vận hành, dựa vào persistence khoảng một tuần. Sau đó quay lại mô hình đã khớp lại, vì mô hình cần các ngày của điều kiện mới.
5. Không thêm tín hiệu giai đoạn 1 vào mô hình dự báo. Chỉ dùng chúng như dấu hiệu định tính (§7.4.4). Cách tốt hơn để thêm thông tin thượng nguồn là theo dõi tải hữu cơ giữa hai bể sát hơn (H1).

## 7.7 Trả lời Q3

| Câu hỏi con | Trả lời (PTN nếu không ghi khác) | Bằng chứng |
|---|---|---|
| Q3a. Tín hiệu S1 có liên quan tới MPR không? | Có, nhưng **dấu phụ thuộc thang thời gian.** Giữa các giai đoạn vận hành quan hệ là âm (trung bình giai đoạn: r −0,65 đến −0,86 cho HPR và tỷ lệ H₂). Trong một giai đoạn nó dương (HPR +0,16 đến +0,42, tỷ lệ H₂ +0,37 đến +0,49). | §7.1, §7.4.1 |
| Q3b. R² xáo trộn 0,74 có chứng tỏ S1 dự đoán được S2 không? | **Không.** Chỉ nhãn giai đoạn đã cho 0,74, số thứ tự ngày cho 0,87, và dữ liệu S1 lệch ngày trung bình 0,60 (p = 0,12). Nó phản ánh thời điểm chung. | §7.2, §7.4.2 |
| Q3c. S1 có dự đoán được MPR trong điều kiện vận hành mới không? | **Một phần, và kém hơn chính S2.** R² khi bỏ một giai đoạn +0,27 (mốc −0,24) so với +0,62 của đặc trưng S2. Thất bại khi S2 tự thay đổi (HRT) và ở chế độ pH 5,5 chưa gặp. CV theo thời gian: −0,37 đến −0,84. | §7.2, §7.4.3 |
| Q3d. Trong một điều kiện ổn định? | **Có.** Đặc trưng S1 giải thích ~30 % độ lệch MPR ngày-qua-ngày (giả dược p = 0,005). Từ 1–2 ngày trước, chúng bổ sung cho đặc trưng riêng của S2 (R² 0,25 → 0,57). Tín hiệu mang thông tin là tỷ lệ H₂/CO₂ trong khí S1. | §7.4.4 |
| Q3e. S1 có đi trước S2 về thời gian không? | **Yếu, khoảng 1 ngày, theo chiều dương.** Kiểm tra kiểu Granger có hiệu chỉnh giai đoạn: +0,059 L/L/d trên 1 SD HPR, Holm p = 0,026, ΔR² 1 %; đối chứng âm không có ý nghĩa. Dự báo ngày hôm sau chỉ từ S1 thất bại (R² kiểm tra −6,9 đến −45). HPR cải thiện dự báo S2 (sai số −40 %) chỉ nhờ lần chuyển chế độ trong cửa sổ kiểm tra. | §7.3, §7.4.5 |
| Q3f. Hai giai đoạn liên kết vật lý qua đâu? | Giữa các điều kiện: cơ chất chưa chuyển hóa. Ở pH 5,5, lượng đường tới S2 gấp năm lần và MPR tăng 31 %, nhưng S2 chỉ bù 13 % năng lượng H₂ đã mất. Trong một điều kiện: hai giai đoạn cùng biến động, có lẽ qua một yếu tố chung như độ đậm nguồn cấp hay hoạt tính vi sinh (cần kiểm chứng). | §7.5 |
| Pilot | Tín hiệu S1 cùng ngày (ORP, tỷ lệ H₂) mang thông tin trong giai đoạn (R² 0,44) và bổ sung cho S2 khi bỏ một giai đoạn (0,16 → 0,44). Không có độ dẫn (trễ 1–3 ≤ 0) và không phép kiểm tra kiểu Granger nào có ý nghĩa. | §7.4.6 |
| Q3g. Nên báo cáo quan hệ và dự đoán đầu ra S2 thế nào? | **Quan hệ:** báo cáo r cả lần chạy và r trong giai đoạn cùng nhau. Quan hệ ổn định là tín hiệu S2: COD removal +, ORP −, pH +. Mọi tín hiệu đầu ra S1 đều đảo dấu. **Dự đoán:** 3 ngày gần nhất của MPR + pH, ORP và tỷ lệ khí S2 (Ridge, khớp lại hằng ngày) là biến dự đoán tốt nhất trước 1–3 ngày (kỹ năng +16 / +21 / +10 % so với persistence, 48–50 dự báo trượt, khoảng 95 % chứa 0), với khoảng 80 % trung thực (độ phủ 79–86 %). Thêm tín hiệu S1 làm kết quả kém đi. Pilot: persistence. | §7.6 |

**Tóm lại trong một câu:** đặc trưng và đầu ra S1 **không dự đoán được đầu ra S2 qua các điều kiện vận hành**. Khả năng dự đoán bề ngoài đến từ lịch vận hành chung, và quan hệ âm cả lần chạy là hiệu ứng giữa các giai đoạn. **Trong một điều kiện ổn định**, giai đoạn 1 mang tín hiệu thật, dương, tầm ngắn (0–2 ngày) về giai đoạn 2. Tín hiệu này quá nhỏ để dự báo MPR: trong dự báo nhân quả nó không thêm gì cho dữ liệu riêng của giai đoạn 2 (§7.6.2). Biến dự đoán MPR tốt nhất trong thực tế dùng giá trị gần đây của chính MPR và các phép đo hằng ngày của giai đoạn 2.

# 8. Những đặc trưng nào đáng được chú ý nhất

Kết quả đầy đủ: [results/feature_focus/](results/feature_focus/).

**Các phép đo hằng ngày có thay được phân tích phòng thí nghiệm không?** Mô hình Ridge và RF ước lượng từng giá trị COD/đường từ các phép đo cùng ngày, rồi kiểm tra trên một giai đoạn vận hành chưa thấy.

- **PTN: không.** Mọi ước lượng đều kém hơn việc dùng lại giá trị phòng thí nghiệm trước đó (MAE 1,23–6,56×).
- **Pilot: không với COD.**

Vì vậy các giá trị đường và COD không thể thay bằng mô hình. Chúng phải được phân tích, mà chỉ được phân tích khoảng 2 ngày một lần.

![Ước lượng kết quả phân tích phòng thí nghiệm từ các phép đo hằng ngày](results/feature_focus/lab_scale/assay_estimate_performance.png)

**Mức quan trọng của đặc trưng** (GRA căn chỉnh dấu + SHAP; bỏ hàm lượng H₂/CH₄/CO₂ vì chúng định nghĩa sản lượng):

| Hạng | Đặc trưng HPR | Tỷ lệ | Đặc trưng MPR | Tỷ lệ |
|---:|---|---:|---|---:|
| 1 | S1 Sugar removal | 19,6 % | **S2 ORP** | 18,2 % |
| 2 | S1 Outlet sugar | 14,0 % | S2 Outlet COD | 12,8 % |
| 3 | **S1 ORP** | 12,2 % | S2 COD removal | 10,9 % |

**Danh sách cần chú ý.** Mỗi biến được xếp nhóm theo hạng GRA/SHAP, theo việc liên hệ của nó có giữ được trong từng giai đoạn vận hành hay không, và theo tần suất nó có sẵn.

| Nhóm | PTN | Pilot |
|---|---|---|
| **1. Chú ý trước hết** (quan trọng, chỉ phân tích khoảng 2 ngày một lần) | **S1 Sugar removal** (HPR #1) và **S1 Outlet sugar** (HPR #2): chiếm 54 % mức quan trọng của HPR và 35 % của MPR, và không mô hình nào thay được | **S1 VSS** (HPR #3) và **S1 Outlet COD** (HPR #4) |
| 2. Theo dõi hằng ngày (quan trọng và đã được xác nhận) | S2 ORP (MPR #1), S1 ORP (HPR #3) | S2 pH (MPR #1), S1 pH (HPR #2) |
| 3. Quan trọng nhưng do xu hướng: cần kiểm chứng trước | S2 Outlet COD, S2 COD removal | S1 COD removal, S2 VSS |
| 4. Thấp hơn | pH, tỷ lệ khí, giá trị đầu vào | ORP, nhiệt độ |

![Danh sách cần chú ý](results/feature_focus/lab_scale/focus_list.png)

**PTN và pilot:**

- Giai đoạn 1 tương tự ở cả hai quy mô (hàm lượng H₂ 38 %, sugar removal ≈ 90 %), nhưng pilot sinh một nửa lượng H₂ trên mỗi lít.
- Giai đoạn 2 khác nhiều nhất (COD removal 25 % so với 64 %).
- Chỉ kết luận "chú ý tải hữu cơ giữa hai bể" là chuyển được giữa hai quy mô; các xếp hạng chi tiết thì không lặp lại.

# 9. Thảo luận: đóng góp cho quá trình sản xuất

## 9.1 Xếp hạng (Q1) → người vận hành cần theo dõi gì

- **Giai đoạn 1:** tỷ lệ H₂ trong biogas và mức chuyển hóa đường mang 82 % sức giải thích. Tỷ lệ H₂ là chỉ báo nhanh nhất: tỷ lệ H₂ giảm cảnh báo việc mất H₂ trước khi HPR hằng ngày được tính.
- **Giai đoạn 2:** ORP và COD removal mang 83 %.
- **Phương pháp:** GRA một mình xếp sai các chỉ báo âm (CO₂, ORP). Xếp hạng dùng để chọn biến cần theo dõi hoặc biến điều khiển phải giữ được dấu.

## 9.2 Tác động (Q2) → mục tiêu vận hành cần kiểm chứng

**Giai đoạn 1:**
- giữ tỷ lệ H₂ trên ~40 % và sugar removal trên ~88 %;
- dưới các ngưỡng này HPR giảm vài L/L/d;
- điều kiện tốt nhất quan sát được là 60 % rỉ đường ở pH ≈ 6;
- ở pilot còn non, pH S1 trên ~6,1 đi cùng nhiều H₂ hơn.

**Giai đoạn 2:**
- giữ ORP dưới khoảng −515 mV; trên mức đó MPR giảm ~0,6 L/L/d (khoảng 70 % MPR trung bình);
- ORP tăng là cảnh báo sớm (lọt khí, quá tải, ức chế);
- COD removal trên ~72 % đánh dấu những ngày vận hành tốt;
- ở pilot, việc pH hồi phục về 7,3 thúc đẩy CH₄.

Các ngưỡng này được quan sát trong một lần chạy mỗi quy mô. Chúng là điểm vận hành ứng viên cần xác nhận, chưa phải tối ưu đã chứng minh.

## 9.3 Học máy → ước lượng đầu ra của chính giai đoạn

- RF/XGBoost ước lượng HPR và MPR cùng ngày từ đặc trưng riêng của giai đoạn với R² CV 0,69–0,79, và 0,41–0,53 cho một giai đoạn mới.
- Bốn đặc trưng mỗi giai đoạn là đủ.
- Các mô hình này có thể kiểm tra chéo lưu lượng kế khí và lấp những ngày lưu lượng kế hỏng. Chúng phụ thuộc vào % loại bỏ từ phân tích PTN, vốn chỉ đo khoảng hai ngày một lần.

## 9.4 Giai đoạn 1 → giai đoạn 2 (Q3) → hai giai đoạn tương tác thế nào

- Giai đoạn 1 **không** dự đoán được giai đoạn 2 qua các điều kiện vận hành. Quan hệ có hai phần:
  - **giữa các điều kiện**, một sự đánh đổi cơ chất âm: phần giai đoạn 1 không chuyển hóa sẽ sang giai đoạn 2;
  - **trong một điều kiện**, biến động cùng chiều, dương, tầm ngắn (0–2 ngày).
- **Hệ quả vận hành:**
  1. **Đừng đánh đổi chuyển hóa ở giai đoạn 1 lấy metan ở giai đoạn 2.** Khi giai đoạn 1 thất bại (pH 5,5), MPR tăng lên 1,21 L/L/d nhưng giai đoạn 2 chỉ bù 13 % năng lượng H₂ đã mất, và năng lượng của quá trình giảm một nửa (63 → 30 kJ/L/d). Ở PTN, mục tiêu năng lượng đạt được bằng cách giữ giai đoạn 1 hoạt động tốt.
  2. **Trong một điều kiện ổn định**, HPR hay tỷ lệ H₂ S1 tăng (tỷ lệ CO₂ giảm) là **dấu hiệu định tính rằng CH₄ sẽ cao hơn trong 1–2 ngày tới**. Nó không cải thiện dự báo nhân quả (§7.6.2).
  3. **Sau mọi thay đổi vận hành, tín hiệu S1 không nói được gì tin cậy về S2** cho tới khi quan hệ mới được học lại. Can thiệp chỉ ở S2 (HRT) là vô hình với S1. Mô hình dự báo phải được huấn luyện lại theo từng điều kiện.
  4. **Để dự đoán MPR**, dùng ba ngày gần nhất của nó cộng pH, ORP và tỷ lệ khí giai đoạn 2, khớp lại hằng ngày, kèm khoảng 80 % (§7.6.3). MPR đo được nằm ngoài khoảng là cảnh báo.
- Thứ thực sự chuyển từ giai đoạn 1 sang giai đoạn 2 là **tải hữu cơ**, và nó chỉ được phân tích khoảng 2 ngày một lần. Đó là lý do các tín hiệu giai đoạn 1 chỉ là biến dự đoán gián tiếp, không ổn định cho giai đoạn 2.

## 9.5 Ý nghĩa tổng hợp

Xếp hạng, tác động, học máy và phân tích liên giai đoạn cùng chỉ tới **tải hữu cơ giữa hai bể**:

- nó là tín hiệu hạng nhất cho HPR;
- % loại bỏ của nó quyết định MPR;
- nó là thứ giai đoạn 1 chuyển sang giai đoạn 2.

**Tải hữu cơ giữa hai bể đáng được chú ý nhất trong mọi đặc trưng được ghi.** Theo dõi nó sát hơn sẽ biến quan hệ gián tiếp, không ổn định giữa S1 và S2 thành một phép đo trực tiếp. Đây là nhóm 1 của danh sách cần chú ý ở cả hai quy mô.

# 10. Giả thuyết cho lần chạy tới

| # | Giả thuyết | Cách kiểm tra | Bằng chứng |
|---|---|---|---|
| H1 | Theo dõi tải hữu cơ giữa hai bể sát hơn làm đầu ra giai đoạn 2 dự đoán được | Phân tích outlet sugar và COD mỗi ngày trong một lần chạy; kiểm tra xem có vượt persistence cho MPR ngày hôm sau không | §7, §8 |
| H2 | pH S1 6,0 cho nhiều H₂ hơn pH 5,5 ở 60 % rỉ đường | Luân phiên các khối pH ≥ 7 ngày, mỗi khối lặp lại | 8,64 so với 1,52 L/L/d, lẫn với sự cố |
| H3 | Giữ tỷ lệ H₂ S1 > 40 % và sugar removal > 88 % giữ HPR cao | Ghi hằng ngày; đối chiếu với HPR ở lần chạy mới | Ngưỡng §5.1 |
| H4 | ORP S2 dưới −515 mV cho thêm ~0,6 L/L/d CH₄ | Ghi ORP liên tục; các giai đoạn điều khiển ORP | §5.1, ρ trong giai đoạn −0,24 |
| H5 | Giữa các điều kiện, chuyển hóa S1 thấp hơn làm tăng CH₄ ở S2 nhưng giảm tổng năng lượng | Thay đổi từng bước pH S1 (mỗi bước lặp lại); đo lượng đường chuyển đi và năng lượng cả hai giai đoạn | §7.5: đường ×5, MPR +31 %, bù 13 % năng lượng |
| H6 | Nguồn cấp đậm hơn làm tăng H₂ trong cùng điều kiện vận hành | Bước thay đổi nồng độ cấp liệu ở tỷ lệ rỉ đường và pH cố định | Inlet sugar ρ +0,39 |
| H7 | Hiệu quả S2 pilot bị giới hạn bởi thời gian khởi động | Chạy pilot ≥ 60 ngày với nguồn cấp không đổi | COD removal S2 pilot 25 % |
| H8 | Trong một điều kiện ổn định, HPR S1 (tỷ lệ H₂/CO₂) dẫn trước MPR khoảng 1 ngày, theo chiều dương | Đăng ký trước phép kiểm tra kiểu Granger có hiệu chỉnh giai đoạn trên một lần chạy ổn định mới | §7.4.4–7.4.5: R² trong giai đoạn 0,32, Holm p = 0,026 |

# 11. Hạn chế

- **Mỗi quy mô một lần chạy.** Mỗi thay đổi vận hành xảy ra một lần, lẫn với thời gian; quan hệ S1–S2 chưa được kiểm tra trong điều kiện lặp lại. Sự đánh đổi giữa các giai đoạn dựa trên một lần đổi pH, trùng với sự cố cấp liệu.
- **Các kiểm tra trong giai đoạn dùng CV xáo trộn trên phân tích đã nội suy.** Giả dược xoay vòng trong giai đoạn kiểm soát điều này, nhưng các ngày kề nhau vẫn chung giá trị nội suy.
- **Phân tích PTN thưa.** 35 ngày phân tích ở PTN, 15 ở pilot; phần còn lại nội suy.
- **Thành phần khí một phần là đầu ra.** HPR = lưu lượng khí × tỷ lệ H₂.
- **Tập kiểm tra ngắn.** 16 / 6 ngày ngẫu nhiên và 15 ngày dự báo.
- **Lần chạy pilot ngắn** (29 ngày): không có mô hình tin cậy và không thể dự báo.
- **Kết quả "ngày nào" sát nhau.** Ở §6.4, kỹ năng từng ngày chỉ khác nhau vài phần trăm và hầu hết khoảng 95 % chứa 0. Chỉ đặc trưng GRA hôm qua cho MPR ngày mai có mức lợi ý nghĩa rõ. Thứ tự chi tiết hơn giữa các ngày không vững.
- **Phân tích đã nội suy trong dự báo.** §6.4 dùng cùng dữ liệu đã tiền xử lý như mọi bước khác. Ngày phân tích bị thiếu được lấp giữa hai ngày đo quanh nó, nên giá trị của nó phản ánh một phần lần đo kế tiếp. Vì vậy dự báo dùng đặc trưng phân tích có thể hơi lạc quan.
- **Giả định tiêu đề pilot.** Các cột `CH4` giai đoạn 1 được đọc là H₂; cần xác nhận.

# 12. Kết luận

1. **Q1, xếp hạng.**
   - HPR PTN: tỷ lệ H₂ và sugar removal (82 % mức quan trọng).
   - MPR PTN: ORP và COD removal (83 %).
   - Pilot: COD removal và pH (S1); pH (S2).
   - Đặc trưng Δ đứng thấp.
   - GRA một mình không tin cậy vì không phân biệt dấu.
2. **Q2, tác động.**
   - HPR tăng ~5 L/L/d khi tỷ lệ H₂ đi qua 30–40 %, và ~1,4 L/L/d khi sugar removal trên 88 %.
   - MPR cao hơn ~0,6 L/L/d khi ORP dưới −515 mV và tăng khi COD removal trên 72 %.
   - Giá trị mức mới quan trọng, không phải thay đổi theo ngày.
3. **Đầu ra của chính từng giai đoạn** dự đoán được ở PTN (RF/XGBoost, R² CV 0,69–0,79) với bốn đặc trưng mỗi giai đoạn.
   **Dự báo trước 1–2 ngày** từ các đặc trưng xếp hạng cao chỉ hiệu quả khi đi cùng quá khứ của chính đầu ra (§6.4):
   - với MPR, đặc trưng hôm qua (ngày t−1) là ngày mạnh nhất (+8 đến +14,5 %); ORP và pH tác động trong 1 ngày, COD removal sau 2–3 ngày;
   - với HPR, không ngày nào trước đó thêm được một cách tin cậy, và "ngày mai = hôm nay" tốt ngang.
4. **Q3, giai đoạn 1 → giai đoạn 2.** Đặc trưng và đầu ra S1 **không** dự đoán được đầu ra S2 qua các điều kiện vận hành:
   - R² xáo trộn 0,74 không hơn nhãn giai đoạn hay dữ liệu lệch ngày;
   - R² theo thời gian ≤ −0,37; bỏ một giai đoạn +0,27 so với +0,62 của đặc trưng riêng S2;
   - R² kiểm tra ngày hôm sau ≤ −6,9 khi không có dữ liệu S2.
   Quan hệ âm cả lần chạy là hiệu ứng giữa các giai đoạn (nghịch lý Simpson). **Trong một điều kiện**, S1 giải thích ~30 % MPR ngày-qua-ngày, dẫn trước nó ~1 ngày với dấu dương, và bổ sung cho dữ liệu S2 (R² 0,25 → 0,57 ở trễ 1). Hạ pH S1 đưa lượng đường gấp năm lần sang S2, nhưng chỉ 13 % năng lượng H₂ đã mất được bù bằng CH₄.
   **Dự đoán giai đoạn 2:** quan hệ ổn định của MPR là tín hiệu giai đoạn 2 (COD removal +, ORP −, pH +). Biến dự đoán tốt nhất trước 1–3 ngày là quá khứ của MPR cộng các phép đo hằng ngày của giai đoạn 2 (kỹ năng +10 đến +21 % so với persistence trên 48–50 dự báo trượt, độ phủ khoảng 80 % là 79–86 %). Tín hiệu giai đoạn 1 không cải thiện được.
5. **Cho quá trình:**
   - dự đoán MPR từ các ngày gần nhất của nó cộng pH, ORP và tỷ lệ khí giai đoạn 2 (+16–21 % so với persistence, khoảng 80 %);
   - giữ giai đoạn 1 hoạt động tốt: giai đoạn 2 không bù được tổn thất của nó;
   - dùng tỷ lệ H₂/HPR S1 làm dấu hiệu sớm 1–2 ngày cho CH₄ trong một điều kiện ổn định;
   - theo dõi tỷ lệ H₂ và ORP;
   - dành sự chú ý nhiều nhất cho tải hữu cơ giữa hai bể: đó là nhóm 1 của danh sách cần chú ý ở cả hai quy mô;
   - kiểm tra H1–H8 trong một lần chạy tới đã đăng ký trước.

# Phụ lục. Bản đồ tệp

| Thư mục | Nội dung |
|---|---|
| [results/feature_analysis/](results/feature_analysis/)`<scale>/<stage>/` | `feature_table.csv` (mọi đặc trưng: mô tả, thống kê, xếp hạng, tác động), `gra_vs_shap.png`, `shap_dependence.png`, `shap_beeswarm.png`, `gra_ranking.png`, `gra_sensitivity.csv`, `variable_*.png`, `cross_validation.csv/.png`, `delta_contribution.csv/.png`, bảng và đường cong theo tiền tố, biểu đồ kiểm tra từng mô hình, `production_timeline_3d.png` |
| [results/cross_stage/](results/cross_stage/)`<scale>/` | Giai đoạn 1 → giai đoạn 2: `cross_stage_scores.csv`, `cross_stage_r2_by_lag.png`, `cross_stage_correlation.csv/.png`, `cross_stage_shap_importance.csv`, `cross_stage_shap.png`; kiểm tra liên kết: `period_decomposition.csv/.png`, `period_relation.csv/.png`, `placebo_shift.csv/.png`, `period_holdout.csv/.png`, `within_period.csv`, `within_period_r2.png`, `within_period_coefficients.csv`, `granger_tests.csv/.png`, `energy_by_period.csv/.png` |
| [results/stage2_prediction/](results/stage2_prediction/)`<scale>/` | Đầu ra giai đoạn 2: `mpr_relationship.csv/.png` (r cả lần chạy và trong giai đoạn của mọi tín hiệu), `rolling_forecasts.csv`, `forecast_skill.csv/.png`, `forecast_intervals.csv`, `forecast_timeline.png`, `forecast_period_errors.csv`, `forecast_equation.csv/.png` |
| [results/ranked_forecast/](results/ranked_forecast/)`<scale>/<stage>/` | HPR và MPR trước 1–2 ngày từ 5 đặc trưng hàng đầu: `top_features.csv`, `lagged_correlation.csv/.png`, `rolling_forecasts.csv`, `forecast_skill.csv`, `day_importance.png`, `lag_ablation.csv`, `day_weights.csv/.png`, `forecast_timeline.png`, `strongest_day.csv`; cấp trên cùng: `strongest_day_summary.csv/.png`, `ranking_comparison.csv` |
| [results/coupled_timeseries/lab_scale/](results/coupled_timeseries/lab_scale/) | Dự báo MPR ngày hôm sau: 522 ứng viên, mô hình được chọn, chỉ số kiểm tra, dòng thời gian, chẩn đoán độ trễ và tự tương quan, lợi ích bootstrap, mức quan trọng, SHAP |
| [results/feature_focus/](results/feature_focus/)`<scale>/` | `monitoring_dataset.csv/.xlsx` và từ điển của nó, `assay_estimate_*`, `good_ranges*`, `operating_*`, `feature_importance*`, `focus_list.csv/.png`; `scale_comparison/` |
| `results/run_manifest.json` | Mã băm nguồn, phiên bản, thời gian chạy và số tệp |
