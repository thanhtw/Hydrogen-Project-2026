# Liên hệ giữa sản lượng hydro và sản lượng metan trong tương lai

*Bản dịch tiếng Việt của [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md). Tên biến, tên tệp, tên cấu hình đầu vào và nhãn trong biểu đồ được giữ nguyên tiếng Anh để khớp với kết quả. Số thập phân dùng dấu phẩy (ví dụ 0,0133).*

**Ký hiệu dùng trong tài liệu**

| Ký hiệu | Ý nghĩa |
|---|---|
| S1 / S2 | Giai đoạn 1 (bể sinh H₂) / giai đoạn 2 (bể sinh CH₄) |
| HPR | Tốc độ sinh hydro (Hydrogen production rate), L/L/d |
| MPR | Tốc độ sinh metan (Methane production rate), L/L/d |
| Persistence | Dự báo "ngày mai = hôm nay" |
| Feature / UseFeature | Hai nhóm đầu vào được đánh dấu trong tệp Excel, phân tích riêng |
| CV MSE | MSE của kiểm định tiến (forward validation) trên giai đoạn phát triển |
| COD / Sugar | Phần trăm COD / đường tổng được loại bỏ (không phải nồng độ) |

## Câu hỏi nghiên cứu và trả lời ngắn

**Thông tin giai đoạn 1 có cải thiện dự đoán tốc độ sinh metan (MPR) trong tương lai không, và tập phép đo tối thiểu nào cho dự đoán hydro và metan đáng tin cậy?**

Thí nghiệm này trả lời phần thứ nhất bằng các dự báo **ngày hôm sau** thực sự: vào cuối ngày *t*, dự đoán MPR giai đoạn 2 của ngày *t*+1 chỉ bằng thông tin có được đến ngày *t*. 15 ngày cuối cùng được giữ lại và không bao giờ được dùng cho bất kỳ lựa chọn nào.

Các phát hiện chính trên dữ liệu hiện có:

1. **Theo quy tắc kiểm định, không mô hình học máy nào tốt hơn việc lặp lại MPR hôm nay ("persistence").** Persistence có sai số kiểm định tiến thấp nhất với khoảng cách rất xa (0,0133, so với 0,057–0,093 của các mô hình học máy), nên nó là lựa chọn tổng thể cho cả hai nhóm đầu vào. Điều này gần như hoàn toàn do fold kiểm định đầu tiên, vốn chỉ huấn luyện trên 14 ngày khởi động (xem [Vì sao kiểm định chọn persistence](#vì-sao-kiểm-định-chọn-persistence)).
2. **Sản lượng hydro ở thượng nguồn (HPR) có ích trong cách thiết lập UseFeature.** Trên 15 ngày giữ lại, +HPR có MSE kiểm tra 0,01413 và R² 0,164. Sai số này thấp hơn 36,9 % so với mô hình chỉ dùng giai đoạn 2 và thấp hơn 21,9 % so với persistence, và khoảng bootstrap của nó nằm hoàn toàn trên 0. Trong cách thiết lập Feature, HPR hầu như không bổ sung gì.
3. **Thêm các đầu vào quá trình của giai đoạn 1 làm dự báo tệ đi nhiều** (R² kiểm tra −5,5 đến −6,3). Giai đoạn giữ lại là một chế độ vận hành khác: MPR cao hơn bao giờ hết, còn hiệu suất loại bỏ đường và HPR của giai đoạn 1 sụt mạnh. Các mô hình học quan hệ của giai đoạn phát triển từ những đầu vào này phải ngoại suy và dự đoán thấp hơn khoảng 0,28–0,30 L/L/d vào mọi ngày kiểm tra (xem [Vì sao các mô hình dùng đầu vào quá trình thất bại](#vì-sao-các-mô-hình-dùng-đầu-vào-quá-trình-thất-bại-giai-đoạn-kiểm-tra-là-một-chế-độ-vận-hành-mới)).
4. **Xếp hạng các phép đo giai đoạn 1 và giai đoạn 2 theo mức độ quan trọng rồi chỉ giữ lại các phép đo đứng đầu cũng không giúp ích** (tập đầu vào mới "Selected S1+S2", [mục bên dưới](#tương-quan-giữa-hai-giai-đoạn-tỷ-lệ-quan-trọng-và-dự-báo-với-biến-được-chọn)). Bảng xếp hạng đặt đường đầu ra và hiệu suất loại bỏ đường của giai đoạn 1 lên đầu, đây chính là các quan hệ bị phá vỡ trong giai đoạn kiểm tra. Mô hình được chọn có sai số kiểm định thấp nhất trong mọi mô hình học máy của UseFeature (0,054) nhưng MSE kiểm tra là 0,156.
5. **Các kết quả này không chứng minh được một tập phép đo tối thiểu đáng tin cậy** hay một mô hình ghép nối tốt hơn một cách tổng quát. Một lần chạy bể phản ứng và 15 ngày kiểm tra có tương quan với nhau là quá ít.

**Quy mô.** Thí nghiệm này dùng **lần chạy quy mô phòng thí nghiệm** (2 L + 2 L, 81 ngày); các con số không thay đổi khi chuyển sang `Data/Data-v2.xlsx`. **Lần chạy quy mô pilot không được phân tích ở đây.** Lần chạy chính thức của pilot có 29 ngày. Sau 6 ngày lịch sử và độ trễ thượng nguồn mà mọi cấu hình cần, chỉ còn tối đa 23 dự báo ngày hôm sau, trong khi thiết kế cần ít nhất 30 cho các fold kiểm định tiến cộng với 15 ngày kiểm tra không bị chạm đến. `results/coupled_timeseries/pilot_scale/<group>/not_run.json` ghi lại điều này. Một dự báo ghép nối ở quy mô pilot cần một lần chạy pilot dài hơn (khoảng 60 ngày trở lên). Sự khác biệt giữa pilot và phòng thí nghiệm được mô tả trong [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md#quy-mô-phòng-thí-nghiệm-và-quy-mô-pilot).

Mọi tốc độ sinh khí và sai số đều dùng thang đo gốc **L/L/d**. MSE có đơn vị (L/L/d)², RMSE và MAE có đơn vị L/L/d, còn R² không có đơn vị.

## Cách chạy và kết quả đầu ra

```bash
pip install -e .
python -m hydrogen_gra.pipeline --only coupled    # khuyến nghị; hoặc chạy trực tiếp module:
python -m hydrogen_gra.coupled
python -m hydrogen_gra.coupled --data Data/Data-v2.xlsx  # chỉ định rõ tệp Excel
python -m hydrogen_gra.coupled --keep-flagged-labels     # giữ giá trị HPR ngày 58 có ghi chú
```

Lần chạy đọc **Data/Data-v2.xlsx** và ghép sheet giai đoạn 1 với sheet giai đoạn 2 của mỗi quy mô. Cặp phòng thí nghiệm là **Lab scale (2L)_1st stage** và **Lab scale (2L)_2nd stage**. (Một tệp Excel cũ với các sheet **1st stage** / **2nd stage** sẽ được ghi vào `two_stage/`.) Mỗi nhóm đầu vào có thư mục riêng:

- [Kết quả Feature](results/coupled_timeseries/lab_scale/Feature/) — tóm tắt: [selected_models.csv](results/coupled_timeseries/lab_scale/Feature/selected_models.csv)
- [Kết quả UseFeature](results/coupled_timeseries/lab_scale/UseFeature/) — tóm tắt: [selected_models.csv](results/coupled_timeseries/lab_scale/UseFeature/selected_models.csv)

Mỗi thư mục chứa 25 biểu đồ PNG, 18 tệp CSV và `provenance.json`. Các mô hình đã khớp được lưu trong `.analysis/coupled_timeseries/`. Chạy lại sẽ ghi đè kết quả. Kết quả theo nhóm đầu vào trong `results/feature_groups/` đến từ một bước riêng; `python -m hydrogen_gra.pipeline` tạo lại cả hai.

## Thuật ngữ chính

| Thuật ngữ | Ý nghĩa trong thí nghiệm này |
|---|---|
| Ngày ra quyết định *t* | Ngày đưa ra dự báo, dùng các phép đo ghi nhận đến cuối ngày *t* |
| Ngày mục tiêu *t*+1 | Ngày có MPR được dự đoán |
| Persistence | Dự báo "ngày mai = hôm nay": MPR dự đoán (*t*+1) = MPR đo được (*t*). Không cần mô hình và là mức cơ sở mà mọi mô hình học máy phải vượt qua |
| Lịch sử (1–3 ngày) | Số ngày liên tiếp của mỗi đầu vào được đưa vào mô hình (*t*, *t*−1, *t*−2) |
| Độ trễ thượng nguồn (0–3 ngày) | Đầu vào giai đoạn 1 bắt đầu lùi lại bao xa. Độ trễ 2 với lịch sử 3 dùng các ngày *t*−2, *t*−3, *t*−4 của giai đoạn 1 |
| Cấu hình đầu vào | Các khối đầu vào mà mô hình nhận: MPR history, Stage 2, + HPR, + Process, + Both (bảng bên dưới) |
| Phát triển / kiểm tra | Mục tiêu phát triển là các ngày 6–65 (60 dòng), dùng cho mọi lựa chọn. Mục tiêu kiểm tra là các ngày 66–80 (15 dòng), chỉ dùng để chấm điểm |
| CV MSE | MSE kiểm định tiến: sai số bình phương trung bình khi mô hình, huấn luyện trên các ngày phát triển trước đó, dự đoán các ngày phát triển sau đó. **Chỉ chỉ số này được dùng để chọn mô hình** |
| MSE / R² kiểm tra | Sai số trên 15 ngày giữ lại. R² = 1 − SSE/SST, trong đó SST là độ phân tán của MPR kiểm tra quanh trung bình của chính nó. **R² < 0 nghĩa là dự báo tệ hơn một đường thẳng nằm ngang ở mức trung bình của giai đoạn kiểm tra**; mức trung bình đó không thể biết trước, nên đây là một tham chiếu khắt khe |
| Skill so với persistence | 1 − MSE kiểm tra / MSE kiểm tra của persistence. Dương nghĩa là tốt hơn persistence |
| Lợi ích MSE so với Stage 2 | Sai số bình phương của mô hình chỉ dùng giai đoạn 2 trừ đi sai số bình phương của cấu hình, lấy trung bình trên các ngày kiểm tra. Dương nghĩa là các đầu vào bổ sung có ích |
| Độ chệch (bias) | Trung bình của (dự đoán − đo được) trên các ngày kiểm tra. Âm nghĩa là dự đoán thấp một cách hệ thống |

## Dữ liệu nào trả lời câu hỏi?

Tệp Excel chứa một lần chạy với **81 quan sát cho mỗi giai đoạn**, các ngày nuôi cấy **0–80**. Hai giai đoạn được ghép theo **mã lần chạy cộng với ngày nuôi cấy**, không bao giờ theo số dòng trong bảng tính.

| Vai trò | Phép đo thực tế |
|---|---|
| Mục tiêu cuối cùng | Tốc độ sinh metan giai đoạn 2 (L/L/d), ngày hôm sau |
| Lịch sử tự hồi quy | MPR đã đo trước đó |
| Sản lượng thượng nguồn | Tốc độ sinh hydro giai đoạn 1 đã đo trước đó (L/L/d) |
| Feature giai đoạn 1 | H₂ content, CO₂ content, pH, Residual total sugar, Residual COD |
| Feature giai đoạn 2 | H₂ content, CH₄ content, pH, ORP, Residual total sugar, Residual COD |
| UseFeature giai đoạn 1 | ΔH₂ content, ΔCO₂ content, ΔpH1, ΔpH2, ΔORP, Total sugar removal, Total COD |
| UseFeature giai đoạn 2 | ΔH₂ content, ΔCH₄ content, ΔpH1, ΔpH2, ΔORP, Total sugar removal, Total COD |
| Phép đo pha lỏng bổ sung ở thượng nguồn | Out COD (g/L), Out total sugar (g/L), giai đoạn 1 |

Feature và UseFeature vẫn là hai thí nghiệm riêng. Nồng độ đầu ra thô của giai đoạn 1 được thêm vào mỗi thí nghiệm có đầu vào quá trình thượng nguồn vì chúng mô tả dòng lỏng được đưa sang giai đoạn 2; chúng không được phân loại lại thành đầu vào được đánh dấu trong tệp Excel. Tuổi của phân tích (số ngày kể từ lần đo COD/đường thật gần nhất) cũng được thêm vào. `feature_dictionary.csv` liệt kê mọi đầu vào đã mở rộng cùng cột nguồn, giai đoạn, độ lệch thời gian và cách tiền xử lý.

Tên đầu vào theo mẫu `S1`/`S2` (giai đoạn) + biến + độ lệch thời gian, ví dụ `S1 Outlet sugar t-2` = đường đầu ra giai đoạn 1 hai ngày trước ngày ra quyết định. `COD` và `Sugar` là **phần trăm loại bỏ**, không phải nồng độ. **Residual COD (%)**, **Total COD (%)** và **Out COD (g/L)** là các đại lượng khác nhau. ΔpH1 là thay đổi giữa hai ngày liền kề; ΔpH2 là độ lệch so với pH tham chiếu của giai đoạn (×100), không phải sai phân bậc hai.

## Chuẩn bị dữ liệu theo thời gian và giả định về thời điểm có dữ liệu

1. Mỗi phép đo được ghi nhận, kể cả sản lượng đo được, được giả định là có sẵn vào cuối ngày nuôi cấy của nó. Thời gian trả kết quả phòng thí nghiệm chưa được biết. Nếu kết quả COD hoặc đường đến muộn hơn, phải dời thời điểm có dữ liệu trước khi xem đây là dự báo vận hành.
2. Giá trị đo chỉ được mang tiếp từ các ngày trước trong cùng lần chạy. Không điền ngược và không nội suy bằng phân tích trong tương lai. Hiện chưa có giới hạn tuổi tối đa cho việc mang tiếp; các giá trị đã cũ cần được xem xét trước khi triển khai.
3. Thay đổi khí, ΔpH1 và ΔORP hằng ngày được tính lại từ **các giá trị quan sát được ở hai ngày liền kề**, không bao giờ tính qua một lần khởi động lại hay một ngày bị thiếu, và không được mang tiếp. Các đầu vào còn thiếu được điền bằng trung vị của fold huấn luyện. Mục tiêu bị thiếu không bao giờ được điền.
4. Lịch sử là 1, 2 hoặc 3 ngày; độ trễ thượng nguồn là 0, 1, 2 hoặc 3 ngày. Độ trễ là một cách căn chỉnh để dự đoán, **không phải** thời gian lưu đã được chứng minh.
5. Các giá trị sản lượng có ghi chú báo thiếu dữ liệu được xem là thiếu. Hiện chỉ có ngày 58 của giai đoạn 1 (dòng 61 trong Excel, `排氣管線未接，數據缺失`, "đường ống thoát khí chưa được nối, thiếu dữ liệu"), có HPR được nhập tay. Khi làm đầu vào, giá trị này được điền bằng trung vị của fold huấn luyện. Một mục tiêu giai đoạn 2 có ghi chú sẽ làm mất ngày dự báo đó. Không có giá trị giai đoạn 2 nào có ghi chú, nên cả 75 dòng dự báo được giữ lại. `provenance.json` ghi lại điều này trong `preparation.flagged_labels`.
6. Việc ghép hai giai đoạn theo cùng ngày là một căn chỉnh vật lý tạm thời. Việc tìm độ trễ kiểm tra các căn chỉnh để dự đoán; nó không xác định quan hệ nhân quả do vận chuyển.

Mọi ứng viên dùng cùng **75 dòng dự báo, mục tiêu ở các ngày 6–80**. Tổ hợp lịch sử cộng độ trễ lớn nhất cần sáu ngày trước đó/hiện tại, nên mục tiêu đầu tiên là ngày 6. `forecast_design.csv` xuất toàn bộ bảng đầu vào kèm số dòng Excel nguồn.

## Mô hình và thiết kế đánh giá

| Cấu hình đầu vào | Đầu vào đưa cho mô hình | Câu hỏi được trả lời |
|---|---|---|
| Persistence | Chỉ MPR hôm nay, không có mô hình | "Ngày mai = hôm nay" tốt đến đâu? |
| MPR history | MPR ở *t*, *t*−1, *t*−2 | Mô hình học máy có cải thiện được so với persistence khi chỉ dùng MPR không? |
| Stage 2 | MPR history + các đầu vào của nhóm ở giai đoạn 2 | Các phép đo quá trình ở hạ nguồn có ích không? |
| + HPR | Stage 2 + lịch sử HPR giai đoạn 1 | Sản lượng hydro thượng nguồn có bổ sung thông tin không? |
| + Process | Stage 2 + các đầu vào của nhóm ở giai đoạn 1 + COD/đường đầu ra | Các phép đo quá trình/pha lỏng thượng nguồn có bổ sung thông tin không? |
| + Both | Stage 2 + HPR + các đầu vào quá trình thượng nguồn | Kết hợp tất cả |
| Selected S1+S2 | MPR history + *k* phép đo đứng đầu của cả hai giai đoạn theo xếp hạng mức độ quan trọng | Chỉ giữ các phép đo quan trọng nhất của giai đoạn 1/giai đoạn 2 có ích không? ([chi tiết](#tương-quan-giữa-hai-giai-đoạn-tỷ-lệ-quan-trọng-và-dự-báo-với-biến-được-chọn)) |

```text
ngày mục tiêu: 6 ────────────────────────────── 65 | 66 ──────── 80 | 81
               phát triển (60 dòng, mọi lựa chọn)  | kiểm tra (15)  | chưa quan sát
fold 1: huấn luyện 6–19 (14 dòng) → kiểm định 21–35
fold 2: huấn luyện 6–34 (29 dòng) → kiểm định 36–50
fold 3: huấn luyện 6–49 (44 dòng) → kiểm định 51–65   (cách một dòng trước mỗi khối kiểm định)
```

Mỗi cấu hình học máy thử Ridge (alpha 10), Random Forest (80 cây, độ sâu 3, lá 3) và XGBoost (60 cây, độ sâu 2, tốc độ học 0,05, lambda 5). Việc điền khuyết, chuẩn hóa đầu vào và chuẩn hóa mục tiêu được khớp bên trong mỗi fold huấn luyện, và dự đoán được đổi về L/L/d trước khi chấm điểm. Seed cố định là 42.

Việc lựa chọn theo một quy tắc cố định, không nhìn vào tập kiểm tra:
1. Với mỗi mô hình × cấu hình, chọn lịch sử và độ trễ có CV MSE gộp thấp nhất (126 ứng viên học máy cho mỗi nhóm với các tập đầu vào cố định, cộng 288 cho Selected S1+S2: 3 mức lịch sử × 4 độ trễ × k = 1–8 × 3 mô hình).
2. Với mỗi cấu hình, giữ mô hình có CV MSE thấp nhất.
3. Lựa chọn tổng thể, kể cả persistence, là phương án có CV MSE thấp nhất.

Khi bằng nhau, ưu tiên phương án ít đầu vào hơn. Mỗi phương án được chọn sau đó được khớp lại trên toàn bộ 60 dòng phát triển và chấm điểm một lần trên 15 ngày kiểm tra.

Đây là dự báo cuốn chiếu **một bước**: MPR đo thật của một ngày kiểm tra trước có thể được dùng để dự báo một ngày kiểm tra sau, nhưng mô hình không được khớp lại trong giai đoạn kiểm tra. Đây không phải là dự báo nhiều ngày chạy tự do.

## Kết quả hiện tại

### Feature

| Tập đầu vào | Mô hình được chọn | Lịch sử / độ trễ | Số đầu vào | CV MSE | MSE kiểm tra | R² kiểm tra | Skill so với persistence |
|---|---|---|---:|---:|---:|---:|---:|
| Persistence | — | 1 / – | 1 | **0,01333** | 0,01809 | −0,070 | 0 |
| MPR history | Ridge | 3 / – | 3 | 0,06814 | 0,01644 | 0,027 | +9,1 % |
| Stage 2 | XGBoost | 1 / – | 9 | 0,09307 | 0,07402 | −3,381 | −309 % |
| + HPR | XGBoost | 1 / 3 | 10 | 0,08614 | 0,07384 | −3,370 | −308 % |
| + Process | Ridge | 1 / 3 | 20 | 0,06144 | 0,12408 | −6,344 | −586 % |
| + Both | Ridge | 1 / 3 | 21 | 0,05763 | 0,11705 | −5,928 | −547 % |

**Ý nghĩa.** Trong cách thiết lập Feature, chỉ MPR history tiến gần đến persistence. Stage 2 và + HPR được chọn là XGBoost, mô hình dự đoán gần như hằng số ≈ 0,95 L/L/d (xem `timeline_stage2.png`). Mô hình cây không thể dự đoán vượt ra ngoài khoảng mục tiêu đã thấy khi huấn luyện (giá trị lớn nhất của giai đoạn phát triển là 1,24), trong khi phần lớn ngày kiểm tra nằm trên mức đó. Thêm HPR không thay đổi điều này (lợi ích 0,00018, khoảng tin cậy chứa 0). Thêm đầu vào quá trình khiến mô hình chuyển sang Ridge, mô hình ngoại suy sai hướng (các mục sau).

![Feature held-out MSE](results/coupled_timeseries/lab_scale/Feature/test_mse_comparison.png)

### UseFeature

| Tập đầu vào | Mô hình được chọn | Lịch sử / độ trễ | Số đầu vào | CV MSE | MSE kiểm tra | R² kiểm tra | Skill so với persistence |
|---|---|---|---:|---:|---:|---:|---:|
| Persistence | — | 1 / – | 1 | **0,01333** | 0,01809 | −0,070 | 0 |
| MPR history | Ridge | 3 / – | 3 | 0,06814 | 0,01644 | 0,027 | +9,1 % |
| Stage 2 | Ridge | 3 / – | 30 | 0,07856 | 0,02241 | −0,326 | −23,9 % |
| + HPR | Ridge | 3 / 3 | 33 | 0,07450 | **0,01413** | **0,164** | **+21,9 %** |
| + Process | Ridge | 3 / 2 | 69 | 0,07926 | 0,11920 | −6,055 | −559 % |
| + Both | Ridge | 3 / 2 | 72 | 0,06612 | 0,10942 | −5,476 | −505 % |

**Ý nghĩa.** + HPR là cấu hình duy nhất vượt rõ ràng cả persistence lẫn Stage 2 trên các ngày giữ lại. Nó dùng ba ngày lịch sử và HPR từ ngày *t*−3 đến *t*−5. 33 đầu vào của nó bao gồm các độ trễ và tuổi phân tích, nên không phải là 33 phép đo độc lập. Lịch sử, độ trễ và mô hình được tinh chỉnh riêng cho từng cấu hình, vì vậy đây là so sánh giữa các quy trình được tinh chỉnh độc lập, không phải tác động nhân quả của việc thêm một biến. Kiểm định vẫn chọn persistence là phương án tổng thể.

![UseFeature held-out MSE](results/coupled_timeseries/lab_scale/UseFeature/test_mse_comparison.png)

### Vì sao R² kiểm tra âm ngay cả với dự báo tốt

MPR kiểm tra biến thiên rất ít (phương sai 0,0169 trên 15 ngày), nên R² rất nhạy. Persistence chỉ lệch trung bình 0,11 L/L/d (MAE 0,114) nhưng vẫn có R² −0,07. Sai số của nó lớn ngang với dao động từ ngày này sang ngày khác, mà dao động đó lại lớn ngang với độ phân tán quanh trung bình kiểm tra. Hãy so sánh MSE và MAE giữa các cấu hình thay vì chỉ đọc R². Tuy nhiên, R² âm lớn (−3 đến −6) thực sự có nghĩa là thất bại hệ thống nghiêm trọng.

### Vì sao kiểm định chọn persistence

Persistence thắng về CV MSE (0,0133 so với ≥ 0,057), nhưng gần như hoàn toàn nhờ fold 1:

| Fold | Mục tiêu huấn luyện (số dòng) | Mục tiêu kiểm định | MPR trung bình huấn luyện → kiểm định | Persistence | MPR history | + HPR | + Both |
|---|---|---|---|---:|---:|---:|---:|
| 1 | ngày 6–19 (14) | 21–35 | 0,28 → 0,80 | **0,0053** | 0,1771 | 0,1858 | 0,1581 |
| 2 | ngày 6–34 (29) | 36–50 | 0,53 → 0,93 | 0,0174 | **0,0120** | 0,0122 | 0,0177 |
| 3 | ngày 6–49 (44) | 51–65 | 0,67 → 0,92 | 0,0173 | **0,0153** | 0,0255 | 0,0225 |

(UseFeature, lịch sử/độ trễ được chọn cho từng cấu hình; MSE tính bằng (L/L/d)².)

Fold 1 huấn luyện trên 14 ngày khởi động, khi MPR trung bình là 0,28, rồi phải dự đoán một giai đoạn có trung bình 0,80. Mọi mô hình học máy đều dự đoán quá thấp ở đó, trong khi persistence chỉ đơn giản đi theo giá trị mới nhất. Ở fold 2 và 3, mô hình học máy tốt ngang hoặc tốt hơn persistence. Gộp cả ba fold khiến fold 1 chi phối. Vì vậy, việc chọn persistence có nghĩa là "mô hình học máy huấn luyện trên dữ liệu khởi động tổng quát hóa kém", không phải "MPR không thể dự báo". Một quy tắc bỏ qua fold khởi động, hoặc một lần chạy dài hơn, có thể chọn khác. Tuy nhiên, thay đổi quy tắc sau khi đã thấy các kết quả này thì sẽ không còn là không nhìn vào tập kiểm tra.

### Vì sao các mô hình dùng đầu vào quá trình thất bại: giai đoạn kiểm tra là một chế độ vận hành mới

Các ngày giữ lại 66–80 khác biệt mạnh so với các ngày phát triển 6–65:

| Đại lượng | Khoảng giai đoạn phát triển (trung bình) | Khoảng giai đoạn kiểm tra (trung bình) |
|---|---|---|
| MPR mục tiêu (L/L/d) | 0,07–1,24 (0,73) | 0,96–1,44 (1,18); 4 trong 15 giá trị kiểm tra vượt mọi giá trị phát triển |
| S2 COD removal (%) | 14,8–71,7 (53,1) | 71,1–89,4 (82,5): hoàn toàn trên khoảng phát triển |
| S1 Sugar removal (%) | 87,6–98,2 (94,7) | 75,1–95,3 (82,8) |
| S1 Outlet sugar (g/L) | 0,50–3,58 (1,24) | 0,84–5,48 (3,32) |
| S1 COD removal (%) | 6,0–21,4 (13,5) | 2,3–12,1 (5,0) |
| HPR (L/L/d) | 2,44–14,55 (7,41) | 0,52–8,08 (2,05) |

Ghi chú trong tệp Excel đánh dấu các thay đổi vận hành vào những ngày này: nguồn cấp 60 % rỉ đường từ ngày 50/51 và pH chuyển sang 5,5 vào ngày 68/69.

Trong giai đoạn phát triển, MPR tăng trong khi hiệu suất loại bỏ đường của giai đoạn 1 vẫn cao và đường đầu ra vẫn thấp, nên các biến thượng nguồn này trở nên tương quan mạnh với MPR (|r| lên đến 0,85, xem bản đồ nhiệt bên dưới). Trong giai đoạn kiểm tra, quan hệ đó bị phá vỡ: MPR tiếp tục tăng trong khi hiệu suất loại bỏ đường của giai đoạn 1 giảm và đường đầu ra tăng. Các mô hình Ridge có đầu vào quá trình thượng nguồn hiểu đường đầu ra cao là "MPR sẽ giảm", nên dự đoán thấp vào mọi ngày:

| Cấu hình UseFeature | Độ chệch kiểm tra (L/L/d) | Phần MSE do độ chệch | Tương quan với giá trị đo |
|---|---:|---:|---:|
| Persistence | +0,001 | 0 % | +0,47 |
| MPR history (Ridge) | −0,051 | 16 % | +0,47 |
| Stage 2 (Ridge) | −0,053 | 12 % | +0,21 |
| + HPR (Ridge) | −0,013 | 1 % | +0,50 |
| + Process (Ridge) | −0,292 | 72 % | −0,25 |
| + Both (Ridge) | −0,279 | 71 % | −0,20 |

Ở nhóm Feature, mẫu hình cũng vậy: + Process và + Both có độ chệch −0,30, còn các mô hình XGBoost có −0,24. Với các mô hình thất bại, khoảng ba phần tư sai số là một độ lệch không đổi, không phải nhiễu. Dự đoán của chúng thậm chí còn đi *ngược* với giá trị đo (tương quan âm). Đây là giới hạn của dữ liệu, một chế độ vận hành chưa từng xuất hiện khi huấn luyện, chứ không phải lỗi lập trình. Đó cũng là lý do điểm kiểm định cao của + Both (CV MSE 0,066 ở độ trễ 2) không chuyển sang được tập kiểm tra.

### Cải thiện của + HPR có thật không?

`upstream_benefit_uncertainty.png` so sánh từng cấu hình với Stage 2 trên cùng các ngày kiểm tra, bằng bootstrap khối trượt ghép cặp (độ dài khối 3, 1.000 lần lấy mẫu lại, các khối không bao giờ vượt qua ranh giới lần chạy). Với UseFeature + HPR, lợi ích MSE trung bình là **0,00828**, với khoảng thăm dò 95 % là **0,00480–0,01372**: nằm trên 0. Với Feature + HPR, giá trị là 0,00018 (−0,00006 đến 0,00035), không phân biệt được với 0. Với 15 ngày có tương quan và một lần chạy bể phản ứng, khoảng này không bao gồm độ bất định do lựa chọn mô hình và không phải bằng chứng nhân quả. Hãy xem nó là "hứa hẹn, cần một lần chạy mới để xác nhận".

## Cách đọc từng biểu đồ

Cùng 18 biểu đồ có cho cả hai nhóm. Hình bên dưới lấy từ UseFeature trừ khi có ghi chú khác.

### Biểu đồ so sánh mô hình

**`validation_mse_comparison.png`, `test_mse_comparison.png`, `test_r2_comparison.png`**: mỗi cấu hình đầu vào một cột, dùng mô hình được kiểm định chọn cho cấu hình đó. Màu cột cố định theo cấu hình (xám persistence, tím MPR history, xanh dương Stage 2, xanh lá + HPR, cam + Process, đỏ + Both, xanh đậm Selected S1+S2).
- *Validation MSE* là chỉ số được dùng để lựa chọn; càng thấp càng tốt. Cột persistence thấp nhất vì lý do đã giải thích ở trên.
- *Test MSE* là điểm trung thực trên dữ liệu giữ lại; càng thấp càng tốt. Hãy so mọi cột với cột persistence màu xám: chỉ các cột thấp hơn nó mới vượt được dự báo đơn giản. Ở UseFeature, chỉ MPR history và + HPR làm được.
- *Test R²*: càng cao càng tốt; 0 là mức "tốt ngang trung bình của giai đoạn kiểm tra". Các cột thấp xa dưới 0 báo hiệu độ chệch hệ thống.
- So sánh biểu đồ kiểm định và kiểm tra cho thấy thứ hạng kiểm định chuyển sang tập kiểm tra được đến đâu. + Both có MSE kiểm định thấp nhất trong mọi cấu hình học máy nhưng MSE kiểm tra tệ thứ hai.

**`selected_models_table.png`**: cùng các con số như `selected_models.csv`, gồm mô hình, lịch sử và độ trễ được chọn cho từng cấu hình, và số đầu vào đã mở rộng.

![UseFeature test R²](results/coupled_timeseries/lab_scale/UseFeature/test_r2_comparison.png)

### Dòng thời gian trên dữ liệu giữ lại

**`timeline_stage2.png`, `timeline_stage2_hpr.png`, `timeline_stage2_process.png`, `timeline_stage2_both.png`**: MPR đo được (đen), dự báo của cấu hình (màu) và persistence (xám nét đứt) trên các ngày mục tiêu 66–80.
- **Persistence là đường đen dịch sang phải một ngày.** Ở chỗ MPR nhảy vọt (ngày 73, 78), persistence chậm một ngày rồi lại sai theo chiều ngược lại. Một mô hình hữu ích phải đoán trước được một phần các biến động này.
- **+ HPR** (xanh lá) bám theo mức của chuỗi đo và làm mượt đường răng cưa. Nó bỏ lỡ các đỉnh đơn ngày nhưng tránh được sai số chậm một ngày của persistence, nên MSE của nó thấp hơn.
- **+ Both / + Process** chạy song song nhưng thấp hơn chuỗi đo khoảng 0,3: độ chệch do chuyển chế độ vận hành.
- **Feature Stage 2 / + HPR (XGBoost)** gần như nằm ngang ở ≈ 0,95: mức trần của mô hình cây.

![UseFeature + HPR timeline](results/coupled_timeseries/lab_scale/UseFeature/timeline_stage2_hpr.png)

![UseFeature + Both timeline](results/coupled_timeseries/lab_scale/UseFeature/timeline_stage2_both.png)

![Feature Stage 2 XGBoost timeline](results/coupled_timeseries/lab_scale/Feature/timeline_stage2.png)

**`selected_forecast_timeline.png`**: dự báo tổng thể được kiểm định chọn (đỏ). Với cả hai nhóm đây là persistence, nên đường đỏ trùng với đường xám nét đứt.

**`selected_predicted_vs_measured.png`**: dự đoán kiểm tra của lựa chọn tổng thể so với giá trị đo. Các điểm nằm trên đường đỏ y = x là hoàn hảo. Với persistence, các điểm phân tán rộng (tương quan 0,47) vì mỗi điểm là "hôm qua so với hôm nay".

### Lựa chọn độ trễ

**`delay_validation_mse.png`**: với mỗi cấu hình thượng nguồn, CV MSE tốt nhất đạt được ở mỗi độ trễ thượng nguồn (0–3 ngày), với CV MSE của mô hình chỉ dùng giai đoạn 2 làm đường tham chiếu nét đứt. Các điểm dưới đường nét đứt nghĩa là đầu vào thượng nguồn có ích khi kiểm định ở độ trễ đó.

| CV MSE theo độ trễ (UseFeature) | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| + HPR | 0,0858 | 0,0851 | 0,0806 | **0,0745** |
| + Process | 0,0991 | 0,0933 | **0,0793** | 0,0951 |
| + Both | 0,1017 | 0,0872 | **0,0661** | 0,0797 |
| Chỉ Stage 2 (tham chiếu) | 0,0786 | | | |

Thông tin thượng nguồn có ích hơn ở độ trễ dài (2–3 ngày) so với cùng ngày. Điều này phù hợp với việc dòng ra giai đoạn 1 cần thời gian để tác động đến giai đoạn 2, nhưng đó là một mẫu hình dự đoán, không phải thời gian lưu đo được. Ở nhóm Feature, + Process và + Both tốt nhất ở độ trễ 3 (0,0614, 0,0576); + HPR nằm trên đường tham chiếu ở mọi độ trễ.

![Validation delay comparison](results/coupled_timeseries/lab_scale/UseFeature/delay_validation_mse.png)

### Bản đồ nhiệt liên hệ thượng nguồn (chỉ giai đoạn phát triển)

**`lagged_correlation.png`**: tương quan giữa từng biến thượng nguồn ở một độ trễ nhất định và MPR ngày hôm sau, chỉ trên các dòng phát triển. Đỏ là dương, xanh là âm; con số là hệ số Pearson r.

**`lagged_difference_correlation.png`**: tương tự, nhưng dùng **thay đổi** từ ngày này sang ngày khác của cả hai chuỗi. Cách này loại bỏ các xu hướng chậm chung.

Cách đọc kết hợp:
- Tương quan *mức* mạnh đi cùng tương quan *thay đổi* yếu nghĩa là hai chuỗi cùng trôi theo nhau qua nhiều tuần nhưng không phản ứng với nhau từng ngày. Mẫu hình đó chỉ ra một xu hướng vận hành chung, không phải một cơ chế nhanh.
- Ở đây, S1 Outlet sugar (r = −0,64 đến −0,85) và S1 Sugar removal (+0,56 đến +0,80) có tương quan mức mạnh và tăng theo độ trễ. Tương quan thay đổi của chúng yếu (|r| ≤ 0,28, phần lớn < 0,2), và không tương quan thay đổi nào vượt |r| = 0,40. Bản thân HPR tương quan yếu và âm (−0,10 đến −0,24).
- Các tương quan mức mạnh chính là những quan hệ bị phá vỡ trong chế độ kiểm tra. Chúng giải thích vì sao các mô hình có đầu vào quá trình trông tốt ở giai đoạn phát triển nhưng thất bại khi kiểm tra. Không bản đồ nhiệt nào được dùng để chọn độ trễ hay chứng minh quan hệ nhân quả.

![Upstream lagged associations](results/coupled_timeseries/lab_scale/UseFeature/lagged_correlation.png)

![Upstream change associations](results/coupled_timeseries/lab_scale/UseFeature/lagged_difference_correlation.png)

### Biểu đồ tự tương quan

**`development_mpr_acf.png`**: tương quan của MPR giai đoạn phát triển với chính nó 1–7 ngày trước đó (cùng lần chạy, cặp ngày chính xác). Giá trị: 0,86, 0,83, 0,79, 0,69, 0,65, 0,59, 0,53. MPR có "trí nhớ" mạnh, đó là lý do persistence và MPR history khó bị vượt qua. Sự suy giảm chậm một phần phản ánh xu hướng tăng trong suốt giai đoạn phát triển chứ không thuần túy là trí nhớ từ ngày này sang ngày khác.

**`test_residual_acf.png`**: tự tương quan của sai số kiểm tra của lựa chọn tổng thể. Vì lựa chọn đó là persistence, sai số bằng thay đổi MPR từ ngày này sang ngày khác. Độ trễ 1 là **−0,34**: một lần tăng có xu hướng được theo sau bởi một lần giảm, chính là đường răng cưa thấy trong các dòng thời gian. Do đó MPR hằng ngày chứa nhiễu xen kẽ mà không mô hình nào có thể dự báo từ mức của hôm qua. Một nguyên nhân có thể đáng kiểm tra là sự khác nhau về giờ đọc đồng hồ đo khí sinh học trong ngày, điều này sẽ chuyển một phần khí từ số đọc của ngày này sang ngày kế tiếp. Với 8–14 cặp cho mỗi độ trễ, không có khẳng định nào về ý nghĩa thống kê.

![Development autocorrelation](results/coupled_timeseries/lab_scale/UseFeature/development_mpr_acf.png)

![Held-out residual autocorrelation](results/coupled_timeseries/lab_scale/UseFeature/test_residual_acf.png)

### Biểu đồ cải thiện ghép cặp

**`upstream_benefit_uncertainty.png`**: với mỗi cấu hình, mức giảm trung bình của sai số bình phương trên các ngày kiểm tra so với Stage 2 (chấm), kèm khoảng bootstrap (thanh). Nằm trên đường 0 nét đứt là tốt hơn Stage 2. Một thanh nằm hoàn toàn trên 0 (UseFeature + HPR, MPR history) cho thấy cải thiện nhất quán trên 15 ngày này. Một thanh cắt qua 0 nghĩa là không có khác biệt rõ ràng. + Process và + Both nằm xa dưới 0 với thanh rộng, một tổn thất lớn và biến động.

![Paired improvement uncertainty](results/coupled_timeseries/lab_scale/UseFeature/upstream_benefit_uncertainty.png)

### SHAP của mô hình ghép nối

SHAP giải thích mô hình **+ Both** được kiểm định chọn, không phải phương án thắng tổng thể là persistence, để có thể xem xét vai trò của các đầu vào thượng nguồn. Giá trị tính bằng L/L/d và đã được kiểm tra tính cộng: giá trị cơ sở + tổng đóng góp = dự đoán. Giá trị cơ sở là dự đoán trung bình trên giai đoạn phát triển, **0,734 L/L/d**.

**`coupled_shap_beeswarm.png`**: mỗi đầu vào một hàng (15 đầu vào đứng đầu cộng "tổng của 57 đầu vào còn lại"), mỗi ngày kiểm tra một chấm. Vị trí ngang cho biết đầu vào đó đẩy dự đoán lên (phải) hoặc xuống (trái) bao nhiêu. Màu là giá trị của đầu vào (đỏ cao, xanh thấp).

**`coupled_shap_importance.png`**: |SHAP| trung bình của mỗi đầu vào, nói cách khác là mức kéo trung bình của nó lên dự đoán.

Đọc các biểu đồ hiện tại (UseFeature + Both, Ridge):
- Với mô hình Ridge, SHAP = hệ số × (giá trị kiểm tra − trung bình giai đoạn phát triển). **Do đó biểu đồ beeswarm cho thấy mỗi đầu vào của ngày kiểm tra nằm cách xa những gì mô hình đã thấy khi huấn luyện bao nhiêu.**
- **MPR t, t−1, t−2 và S2 COD t…t−2 dương vào mọi ngày kiểm tra** (+0,02 đến +0,11): MPR kiểm tra và hiệu suất loại bỏ COD giai đoạn 2 đều trên trung bình phát triển, nên chúng đẩy dự báo lên.
- **S1 Outlet sugar t−2…t−4 (đỏ, cao) và S1 Sugar t−2/t−3 (xanh, thấp) kéo dự báo xuống**, mỗi đầu vào tới −0,07. Đây là các phép đo đường giai đoạn 1 đã thay đổi trong chế độ kiểm tra.
- Kết quả ròng vẫn thấp hơn nhiều so với giá trị đo 0,96–1,44, chính là độ chệch −0,28 thấy trong dòng thời gian.

Các thành phần có |SHAP| trung bình lớn nhất là MPR t−1 (0,065), S2 COD t−2 (0,061), MPR t (0,058), S2 COD t−1 (0,052), S1 Outlet sugar t−2 (0,047) và S1 Sugar t−2 (0,047). Trong mô hình Feature + Both, đó là MPR t (0,116), S1 Residual sugar t−3 (0,082), S2 Residual COD t (0,068), S1 Outlet sugar t−3 (0,063) và HPR t−3 (0,050).

Các thứ hạng này mô tả một mô hình có độ chính xác kiểm tra kém. Chúng **không phải** ưu tiên điều khiển đã được kiểm định, và không phải lý do để tăng hay giảm bất kỳ biến nào. Các độ trễ tương quan với nhau có thể chia lại mức độ quan trọng cho nhau.

![Coupled SHAP](results/coupled_timeseries/lab_scale/UseFeature/coupled_shap_beeswarm.png)

![Coupled SHAP importance](results/coupled_timeseries/lab_scale/UseFeature/coupled_shap_importance.png)

## Tương quan giữa hai giai đoạn, tỷ lệ quan trọng và dự báo với biến được chọn

Phần này đặt ra hai câu hỏi: (1) các phép đo giai đoạn 1 và giai đoạn 2 liên hệ với nhau và với MPR ngày hôm sau như thế nào, và (2) một dự báo chỉ dùng các phép đo quan trọng nhất của cả hai giai đoạn có tốt hơn dùng tất cả không.

### Bước 1: tương quan và tỷ lệ quan trọng (chỉ các ngày phát triển)

**`cross_stage_correlation.png` / `cross_stage_difference_correlation.png`**: hệ số Pearson r giữa mọi phép đo giai đoạn 1 (hàng, gồm cả HPR và COD/đường đầu ra) và mọi phép đo giai đoạn 2 (cột, gồm cả MPR), trong cùng ngày. Tệp CSV còn chứa độ trễ 1–3 ngày của giai đoạn 1. Biểu đồ thứ nhất dùng mức; biểu đồ thứ hai dùng thay đổi từ ngày này sang ngày khác, loại bỏ các xu hướng chậm chung.

Các liên hệ UseFeature mạnh nhất:

| Giai đoạn 1 | Giai đoạn 2 | Độ trễ giai đoạn 1 | r mức | r thay đổi |
|---|---|---:|---:|---:|
| S1 Outlet sugar | MPR | 3 | −0,82 | −0,19 |
| S1 Sugar removal | MPR | 3 | +0,76 | +0,15 |
| S1 Outlet COD | S2 ΔpH2 | 0 | +0,78 | +0,29 |
| S1 Outlet sugar | S2 Sugar removal | 0 | +0,73 | +0,46 |
| S1 Outlet COD | S2 COD removal | 0 | −0,12 | **+0,83** |
| S1 Outlet sugar | S2 COD removal | 0 | −0,58 | −0,69 |

Đường đầu ra và hiệu suất loại bỏ đường của giai đoạn 1 bám theo MPR rất mạnh ở thang mức nhưng hầu như không bám theo từng ngày: một xu hướng chung, không phải phản ứng nhanh. COD đầu ra giai đoạn 1 và hiệu suất loại bỏ COD giai đoạn 2 cho mẫu hình ngược lại: tương quan mức yếu nhưng tương quan thay đổi cùng ngày mạnh (+0,83). **Điều này phần lớn là do số học, không phải phản ứng của quá trình.** Trong tệp Excel, COD đầu vào giai đoạn 2 *chính là* COD đầu ra giai đoạn 1, và hiệu suất loại bỏ COD giai đoạn 2 = 100 × (1 − COD đầu ra S2 / COD đầu ra S1). Khi COD đầu ra giai đoạn 1 tăng mà COD đầu ra giai đoạn 2 thay đổi ít hơn, hiệu suất loại bỏ giai đoạn 2 tăng theo định nghĩa. (Đường cũng vậy.) Liên hệ này vẫn cho thấy không thể biết hiệu suất loại bỏ giai đoạn 2 nếu không có phép đo giữa hai bể, nhưng nó không phải bằng chứng độc lập rằng hai giai đoạn phản ứng với nhau. HPR chỉ tương quan yếu với mọi phép đo giai đoạn 2 (|r| ≤ 0,19).

**`feature_importance_rate.png`** xếp hạng từng phép đo giai đoạn 1 và giai đoạn 2 đối với MPR ngày hôm sau. MPR history luôn có trong mô hình và không được xếp hạng; tuổi phân tích không được xếp hạng. Mọi độ trễ của một phép đo được tính là một phép đo. Điểm số là trung bình của ba thành phần, mỗi thành phần được chia cho giá trị lớn nhất của nó để về khoảng 0–1:

- **mức**: |Spearman ρ| lớn nhất với MPR ngày hôm sau trên các độ trễ mà mô hình có thể dùng;
- **thay đổi**: |Pearson r| lớn nhất giữa các thay đổi từ ngày này sang ngày khác;
- **rừng**: mức độ quan trọng theo độ giảm tạp chất (impurity) của Random Forest (300 cây, độ sâu 4), cộng trên các độ trễ của phép đo.

**Tỷ lệ quan trọng (%)** là điểm số đó chia cho tổng, nên các tỷ lệ cộng lại bằng 100. Các thành phần và độ trễ tốt nhất nằm trong `feature_importance_rate.csv`.

| Hạng | Feature | Tỷ lệ | UseFeature | Tỷ lệ |
|---:|---|---:|---|---:|
| 1 | S2 ORP | 14,0 % | S1 Outlet sugar | 12,2 % |
| 2 | S2 H₂ content | 8,8 % | S1 Sugar removal | 11,0 % |
| 3 | S1 Outlet sugar | 8,6 % | S2 COD removal | 8,8 % |
| 4 | S2 Residual COD | 8,5 % | S2 ΔpH2 | 8,7 % |
| 5 | S2 pH | 8,0 % | S1 Outlet COD | 7,1 % |
| … | HPR (cuối cùng, hạng 14) | 3,1 % | HPR (hạng 15 trên 17) | 3,5 % |

Bảng xếp hạng **không ổn định theo thời gian**. Khi tính lại trên các dòng huấn luyện của từng fold (`fold_feature_rankings.csv`), ba vị trí đầu hoàn toàn khác nhau ở fold 1 (các ngày khởi động 6–19) và fold 2. Hãy xem bảng xếp hạng là mô tả của giai đoạn phát triển, không phải một thứ tự ưu tiên đo lường cố định.

![Importance rate](results/coupled_timeseries/lab_scale/UseFeature/feature_importance_rate.png)

![Cross-stage correlation](results/coupled_timeseries/lab_scale/UseFeature/cross_stage_correlation.png)

### Bước 2: dự báo với các phép đo được chọn

Tập đầu vào **Selected S1+S2** là MPR history cộng với *k* phép đo đứng đầu bảng xếp hạng, từ giai đoạn bất kỳ, với tất cả độ trễ của chúng. Độ trễ giai đoạn 2 bắt đầu từ *t*; độ trễ giai đoạn 1 bắt đầu từ *t* − độ trễ thượng nguồn, như ở các tập đầu vào thượng nguồn khác. *k* (1–8), lịch sử (1–3), độ trễ (0–3) và mô hình được chọn theo cùng quy tắc kiểm định tiến như mọi tập đầu vào khác. Việc lựa chọn không nhìn trộm các ngày kiểm định hay kiểm tra:

- **bên trong mỗi fold kiểm định, bảng xếp hạng được tính lại chỉ từ các dòng huấn luyện của fold đó**, và dùng *k* phép đo đứng đầu theo bảng xếp hạng của fold đó;
- mô hình cuối cùng dùng bảng xếp hạng từ toàn bộ 60 dòng phát triển và được chấm điểm một lần trên 15 ngày kiểm tra.

| Nhóm | Mô hình | k | Lịch sử / độ trễ | Phép đo được chọn | Số đầu vào | CV MSE | MSE kiểm tra | R² kiểm tra | Độ chệch kiểm tra |
|---|---|---:|---|---|---:|---:|---:|---:|---:|
| Feature | Ridge | 4 | 2 / 3 | S2 ORP, S2 H₂ content, S1 Outlet sugar, S2 Residual COD | 10 | 0,0661 | 0,0876 | −4,19 | −0,24 |
| UseFeature | Ridge | 1 | 3 / 3 | S1 Outlet sugar | 6 | **0,0542** | 0,1556 | −8,21 | −0,33 |

**`selected_k_validation_mse.png`** cho thấy MSE kiểm định tốt nhất ứng với mỗi *k*. Ở UseFeature, Ridge với k = 1–3 vượt mọi cấu hình dùng tất cả đầu vào khi kiểm định, và kiểm định vẫn ưu tiên persistence là phương án tổng thể. **`timeline_stage1_stage2_selected.png`** cho thấy kết quả trên dữ liệu giữ lại: sau ngày 69, dự báo giảm xuống ≈ 0,75–0,85 trong khi MPR đo được tăng lên 1,1–1,4.

**Vì sao thất bại.** Bảng xếp hạng mức độ quan trọng ưu tiên bất cứ thứ gì bám theo MPR tốt nhất trong giai đoạn phát triển, và đó là đường giai đoạn 1. Trong chế độ kiểm tra, hiệu suất loại bỏ đường giai đoạn 1 sụt mạnh và đường đầu ra tăng trong khi MPR tiếp tục tăng (xem [mục về chế độ vận hành](#vì-sao-các-mô-hình-dùng-đầu-vào-quá-trình-thất-bại-giai-đoạn-kiểm-tra-là-một-chế-độ-vận-hành-mới)). Với ít đầu vào hơn, mô hình càng dựa nặng vào một quan hệ đó, nên độ chệch của nó lớn hơn của + Both. Bootstrap ghép cặp xác nhận tổn thất so với Stage 2: −0,133 (−0,221 đến −0,044) ở UseFeature và −0,014 (−0,033 đến −0,004) ở Feature. `selected_shap_beeswarm.png` cho thấy trực tiếp điều này: S1 Outlet sugar (độ trễ t−3 đến t−5) cộng thêm +0,06 vào các ngày kiểm tra 66–69. Từ ngày 70, nó kéo dự báo xuống, tới −0,20 đến −0,28 L/L/d từ ngày 73 trở đi.

**Điều này có nghĩa là gì.** Trên lần chạy này, việc chọn phép đo thượng nguồn dựa trên mức độ quan trọng tìm ra các biến trôi cùng MPR, không phải các biến điều khiển MPR. Trong thông tin thượng nguồn, chỉ HPR ở UseFeature (+ HPR) cải thiện được dự báo trên dữ liệu giữ lại, và HPR lại xếp gần cuối theo mức độ quan trọng. Muốn dùng bảng xếp hạng tốt hơn cần dữ liệu huấn luyện có bao gồm chế độ vận hành mới (thêm lần chạy), hoặc một bảng xếp hạng chỉ dựa trên thay đổi từ ngày này sang ngày khác. Biến thể đó phải được cố định **trước khi** nhìn vào giai đoạn kiểm tra của một lần chạy mới; chọn nó bây giờ, sau khi đã thấy các kết quả kiểm tra này, sẽ không còn là không nhìn vào tập kiểm tra.

![Validation versus k](results/coupled_timeseries/lab_scale/UseFeature/selected_k_validation_mse.png)

![Selected S1+S2 timeline](results/coupled_timeseries/lab_scale/UseFeature/timeline_stage1_stage2_selected.png)

## Ngày tiếp theo chưa quan sát

Sau khi đánh giá, lựa chọn tổng thể dự báo ngày 81. Nếu mô hình học máy thắng, nó sẽ được khớp lại trên toàn bộ 75 dòng trong một mô hình triển khai riêng, không bao giờ dùng cho điểm số lịch sử. Persistence thắng ở cả hai nhóm, nên dự báo là MPR đo được hôm nay: **1,22316 L/L/d**. Đây là dự báo chưa được kiểm chứng và không có khoảng bất định đã hiệu chỉnh. Xem `next_day_prediction.csv`.

## Bản đồ tệp CSV và mã nguồn

| Tệp | Nội dung |
|---|---|
| `model_candidates.csv` | Tất cả 414 ứng viên lịch sử/độ trễ/k/mô hình với sai số CV giai đoạn phát triển (nguồn của biểu đồ độ trễ) |
| `model_test_metrics.csv` | Phương án được chọn trên giai đoạn phát triển cho mỗi mô hình × cấu hình, cộng persistence: MSE/RMSE/MAE/R² và skill so với persistence |
| `selected_models.csv` | Một mô hình được kiểm định chọn cho mỗi cấu hình cộng persistence (nguồn của các biểu đồ so sánh và bảng ở trên) |
| `predictions.csv` | Mục tiêu đo được, ngày ra quyết định/ngày mục tiêu, phân vùng dữ liệu và mọi dự báo được chọn. Các dòng phát triển là giá trị khớp trong mẫu, không phải ước lượng kiểm định |
| `forecast_design.csv` | Toàn bộ bảng đầu vào nhân quả kèm số dòng Excel nguồn |
| `feature_dictionary.csv` | Tên đầu vào đã mở rộng, cột nguồn, độ trễ và cách tiền xử lý |
| `upstream_benefit.csv` | Chênh lệch MSE kiểm tra ghép cặp so với Stage 2 và khoảng bootstrap |
| `upstream_lag_associations.csv` | Tương quan mức/thay đổi trên giai đoạn phát triển kèm số cặp (nguồn của các bản đồ nhiệt) |
| `development_mpr_acf.csv`, `test_residual_acf.csv` | Tự tương quan kèm số cặp |
| `coupled_shap_importance.csv`, `coupled_shap_values.csv` | Mức độ quan trọng trung bình của + Both và đóng góp theo từng ngày kiểm tra kèm giá trị cơ sở |
| `selected_shap_importance.csv`, `selected_shap_values.csv` | Tương tự cho mô hình Selected S1+S2 |
| `cross_stage_correlation.csv` | Tương quan mức và thay đổi giữa giai đoạn 1 × giai đoạn 2 ở độ trễ giai đoạn 1 là 0–3, chỉ giai đoạn phát triển |
| `feature_importance_rate.csv` | Bảng xếp hạng mức độ quan trọng và tỷ lệ quan trọng (%) của mọi phép đo giai đoạn 1/giai đoạn 2, chỉ giai đoạn phát triển |
| `fold_feature_rankings.csv` | Cùng bảng xếp hạng đó tính lại trên các dòng huấn luyện của từng fold kiểm định (bảng xếp hạng thực sự được dùng khi lựa chọn) |
| `next_day_prediction.csv` | Dự báo ngày 81, ghi rõ là chưa được chấm điểm |

- `hydrogen_gra/coupled_data.py`: căn chỉnh hai giai đoạn, chuẩn bị phép đo theo nguyên tắc nhân quả, xử lý nhãn có ghi chú, từ điển đầu vào có độ trễ.
- `hydrogen_gra/coupled_evaluation.py`: lựa chọn bằng kiểm định tiến, chấm điểm trên dữ liệu giữ lại, bootstrap, ACF và các liên hệ.
- `hydrogen_gra/coupled_plots.py`: mỗi so sánh và chẩn đoán là một biểu đồ riêng.
- `hydrogen_gra/coupled_explain.py`: SHAP theo đơn vị vật lý với kiểm tra tính cộng.
- `hydrogen_gra/coupled_importance.py`: tương quan giữa hai giai đoạn, xếp hạng mức độ quan trọng và chọn *k* cột đứng đầu.
- `hydrogen_gra/coupled.py`: điều phối, xuất CSV, mô hình và thông tin nguồn gốc.

## Liên quan: thiết kế cảm biến và khoảng giá trị vận hành

[SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md) dùng cùng tệp Excel cho một câu hỏi khác: cảm biến mới nên đo những gì và nên thử những giá trị vận hành nào trong lần chạy tiếp theo. Phần kiểm tra soft sensor của nó cho thấy tải hữu cơ ở đầu ra giai đoạn 1, liên kết hằng ngày giữa hai giai đoạn mạnh nhất tìm thấy ở đây, không thể ước lượng được từ các cảm biến online hiện có.

## Quan hệ với bài báo mẫu và các bước nghiên cứu tiếp theo

Bài báo mẫu là động lực cho việc so sánh đầu vào, báo cáo MSE/R² và giải thích mô hình. Cách chia huấn luyện/kiểm tra ngẫu nhiên và nội suy toàn chuỗi của nó không phải bằng chứng về hiệu năng trong tương lai. Thí nghiệm này cố ý dùng đánh giá theo trình tự thời gian và chỉ chuẩn bị dữ liệu từ quá khứ, và không khẳng định rằng bài báo đã dùng các phương pháp này.

Kết quả gợi ý các bước tiếp theo:

1. **Xác nhận kết quả + HPR trên một lần chạy mới.** Đây là tín hiệu thượng nguồn duy nhất cải thiện được dự báo trên dữ liệu giữ lại, và khoảng tin cậy của nó nằm trên 0, nhưng nó chỉ dựa trên 15 ngày.
2. **Bao phủ nhiều chế độ vận hành hơn trong dữ liệu huấn luyện.** Thất bại của các mô hình có đầu vào quá trình đến từ một chế độ vận hành (MPR cao, hiệu suất loại bỏ đường giai đoạn 1 sụt mạnh, pH 5,5) không có trong giai đoạn phát triển. Thêm lần chạy, hoặc thêm các đầu vào về điều kiện vận hành như tỷ lệ rỉ đường trong nguồn cấp và điểm đặt pH, sẽ giúp mô hình học được các thay đổi này thay vì phải ngoại suy.
3. **Quyết định trước cách xử lý dữ liệu khởi động khi kiểm định.** Fold 1 (14 ngày khởi động) quyết định việc chọn persistence. Đăng ký trước một quy tắc, chẳng hạn loại bỏ giai đoạn khởi động hoặc gán trọng số cho các fold, trước lần chạy tiếp theo sẽ giữ cho việc lựa chọn trung thực.
4. **Tìm hiểu nhiễu xen kẽ từ ngày này sang ngày khác** (tự tương quan phần dư ở độ trễ 1 là −0,34), ví dụ thời điểm đọc đồng hồ đo. Giảm được nhiễu này sẽ nâng mức trần cho mọi dự báo.
5. **Với tập phép đo tối thiểu**, chạy một quy trình lựa chọn chỉ trên giai đoạn phát triển, giữ tất cả độ trễ và tuổi của một phép đo phòng thí nghiệm cùng nhau, và xác nhận trên một lần chạy độc lập. Số đầu vào hiện tại là số đầu vào đã mở rộng, không phải số phép đo. Một lần chạy ngắn không đủ để biện minh cho các mô hình hồi quy sâu (deep recurrent) hay các khẳng định nhân quả hoặc Granger.
