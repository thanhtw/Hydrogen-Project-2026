# Kết quả theo nhóm đầu vào: biểu đồ, bảng và cách diễn giải

*Bản dịch tiếng Việt của [FEATURE_GROUP_RESULTS.md](FEATURE_GROUP_RESULTS.md). Tên biến, tên tệp và nhãn trong biểu đồ được giữ nguyên tiếng Anh để khớp với kết quả. Số thập phân dùng dấu phẩy (ví dụ 0,82).*

**Ký hiệu dùng trong tài liệu**

| Ký hiệu | Ý nghĩa |
|---|---|
| Giai đoạn 1 / giai đoạn 2 | Bể sinh H₂ / bể sinh CH₄ |
| HPR | Tốc độ sinh hydro (Hydrogen production rate), L/L/d |
| MPR | Tốc độ sinh metan (Methane production rate), L/L/d |
| Feature / UseFeature | Hai nhóm đầu vào được đánh dấu trong tệp Excel, phân tích riêng |
| GRA | Phân tích quan hệ xám (Grey Relational Analysis) |
| SHAP | Giá trị đóng góp của từng đầu vào vào dự đoán của mô hình |
| Tiền tố (prefix) *k* | Tập gồm *k* đầu vào đầu tiên theo thứ tự GRA |
| COD / Sugar | Phần trăm COD / đường tổng được loại bỏ (không phải nồng độ) |
| Quy mô phòng thí nghiệm / pilot | Lab scale (bể 2 L + 2 L) / pilot scale (bể 60 L + 550 L) |

Trang này là hướng dẫn duy nhất cho **phân tích theo nhóm đầu vào** trong `results/feature_groups/`. Giai đoạn 1 dự đoán **tốc độ sinh hydro**, giai đoạn 2 dự đoán **tốc độ sinh metan**, và mỗi giai đoạn được phân tích riêng với hai nhóm đầu vào **Feature** và **UseFeature**. Tệp `Data/Data-v2.xlsx` chứa hai quy mô. **Mục 2–4 mô tả quy mô phòng thí nghiệm** (2 L + 2 L, `results/feature_groups/lab_scale/`); các con số này không đổi so với lần chạy trước với `Data.xlsx`. **Mục 4b mô tả quy mô pilot** (60 L + 550 L, `results/feature_groups/pilot_scale/`). Mọi biểu đồ và tệp CSV đều có liên kết bên dưới, kèm theo những gì kết quả chứng minh được và không chứng minh được.

Bộ kết quả còn lại của dự án, dự báo metan ngày hôm sau có dùng đầu vào giai đoạn 1 ở thượng nguồn, nằm trong `results/coupled_timeseries/` và được mô tả trong [COUPLED_TIMESERIES_VI.md](COUPLED_TIMESERIES_VI.md). Phân tích đó chỉ chạy trên quy mô phòng thí nghiệm, vì lần chạy pilot 29 ngày quá ngắn cho thiết kế này. Bước kiểm định của nó chọn persistence ("ngày mai = hôm nay") là phương án tổng thể. UseFeature +HPR cải thiện kết quả so sánh trên tập kiểm tra cuối, nhưng việc dự báo tin cậy với số phép đo tối thiểu vẫn chưa được chứng minh.

- Tạo lại toàn bộ kết quả: `python -m hydrogen_gra.pipeline` (xem [README §0](README.md#0-run-all-results-with-one-command)).
- Chi tiết tính toán và quan hệ với bài báo tham khảo: [README.md](README.md).

**Kết quả hiện tại: 151 tệp PNG riêng và 56 tệp CSV** (phòng thí nghiệm 77 + 28, pilot 74 + 28). Các đại lượng sản lượng và SHAP dùng đơn vị L/L/d. Trong biểu đồ, `COD` và `Sugar` là phần trăm loại bỏ COD và loại bỏ đường tổng, không phải nồng độ; các đại lượng còn lại (residual) tương ứng là biến riêng. Biểu đồ dùng tên ngắn gọn không kèm đơn vị; thư mục cho biết giai đoạn và nhóm.

## 1. Phân tích trả lời câu hỏi gì

| Câu hỏi | Bằng chứng hiện có | Kết luận phù hợp |
|---|---|---|
| Biến nào có dạng biến thiên giống sản lượng? | Xếp hạng GRA cho từng giai đoạn/nhóm (min–max + chia trung bình), kèm kiểm tra độ nhạy chỉ dùng min–max | Liên hệ mô tả, chỉ trong phạm vi nhóm; thứ tự của UseFeature giai đoạn 1 và Feature giai đoạn 2 phụ thuộc vào cách tiền xử lý |
| Mô hình đã khớp dựa vào biến nào? | SHAP của Random Forest dùng tất cả đầu vào, cho từng giai đoạn/nhóm, đã kiểm tra tái tạo | Mức độ mô hình dựa vào biến, không phải quan hệ điều khiển nhân quả |
| Số đầu vào ảnh hưởng đến điểm số thế nào? | Năm thuật toán, mọi tiền tố GRA, cùng một tập dòng kiểm tra ngẫu nhiên | Đánh đổi theo số đầu vào quan sát được trên cách chia này |
| Năm mô hình dùng tất cả đầu vào so với nhau thế nào? | Biểu đồ phân tán trên tập kiểm tra, biểu đồ cột R² và CSV đủ độ chính xác | Kết quả kiểm tra hồi cứu có thể so sánh được giữa các mô hình |
| Dự đoán bám theo thời gian nuôi cấy thế nào? | Dải 3D thực nghiệm/dự đoán | Hình ảnh toàn chuỗi, có cả các quan sát huấn luyện đã được khớp |
| Giai đoạn 1 có cải thiện dự báo MPR giai đoạn 2 trong tương lai không? | Quy trình ghép nối riêng, theo trình tự thời gian | Xem [COUPLED_TIMESERIES_VI.md](COUPLED_TIMESERIES_VI.md) |
| Tập phép đo tối thiểu đáng tin cậy là gì? | Các tiền tố tốt nhất quan sát được trên một tập kiểm tra dùng lại nhiều lần | Có ứng viên; độ tin cậy và số cảm biến tối thiểu chưa được chứng minh |

## 2. Dữ liệu và tập quan sát

Nguồn dữ liệu quy mô phòng thí nghiệm là các sheet `Lab scale (2L)_*` của `Data/Data-v2.xlsx` (giống hệt `Data/Data.xlsx` trước đây), với 81 quan sát hằng ngày có nhãn cho mỗi giai đoạn. Nội suy trong cùng lần chạy và việc loại các phân tích đầu tiên chưa xác định được giữ lại các ngày 2–80.

**Loại bỏ do chất lượng dữ liệu.** Ngày 58 của giai đoạn 1 (dòng 61 trong Excel) có ghi chú `排氣管線未接，數據缺失` ("đường ống thoát khí chưa được nối, thiếu dữ liệu"). Tốc độ khí sinh học của ngày này, và do đó giá trị sản lượng, được nhập tay chứ không phải đo bằng đồng hồ. Mặc định giá trị này bị loại khỏi vai trò nhãn (Label); các đầu vào đo được của ngày đó vẫn tham gia vào nội suy. Còn lại **78 dòng giai đoạn 1 (62 huấn luyện / 16 kiểm tra)** và **79 dòng giai đoạn 2 (63 / 16)**, dùng chung cho cả hai nhóm đầu vào của mỗi giai đoạn. Việc loại dòng này làm thay đổi cách chia với seed 42, nên điểm số giai đoạn 1 không so sánh được với kết quả tạo ra trước khi loại. Tùy chọn `--keep-flagged-labels` khôi phục tập quan sát cũ.

Feature và UseFeature là hai nhóm đánh dấu chính xác và không giao nhau: năm đầu vào Feature ở giai đoạn 1 và sáu ở giai đoạn 2, bảy đầu vào UseFeature ở mỗi giai đoạn. Các nhóm này bao gồm cả thay đổi hằng ngày và phần trăm còn lại/loại bỏ được tính ra từ các phép đo khác, nên số cột không bằng số phép đo độc lập hay số cảm biến. Các phân tích COD/đường thưa thớt chỉ cho 35 cặp quan sát thực sự cho mỗi biến. Biểu đồ phân tán theo biến chỉ vẽ các cặp quan sát thật; giá trị nội suy không được vẽ thêm như phân tích thật.

## 3. Tải về và tóm tắt (quy mô phòng thí nghiệm)

| Giai đoạn | Biến đáp ứng | Nhóm | R² | MSE | Dự đoán | Độ nhạy GRA |
|---|---|---|---|---|---|---|
| 1 | Tốc độ sinh hydro | Feature | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/Feature/gra_sensitivity.csv) |
| 1 | Tốc độ sinh hydro | UseFeature | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/gra_sensitivity.csv) |
| 2 | Tốc độ sinh metan | Feature | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/gra_sensitivity.csv) |
| 2 | Tốc độ sinh metan | UseFeature | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_table.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/predictions_all_features.csv) | [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/gra_sensitivity.csv) |

Mỗi tệp CSV của bảng có cùng hàng và cột với tệp PNG tương ứng, với đầy đủ độ chính xác.

### So sánh khi dùng tất cả đầu vào

| Giai đoạn / nhóm | Mô hình có MSE thấp nhất khi dùng tất cả đầu vào | Số đầu vào | R² kiểm tra | MSE kiểm tra |
|---|---|---:|---:|---:|
| Giai đoạn 1 / Feature | KNN | 5 | 0,8200 | 2,5901 |
| Giai đoạn 1 / UseFeature | RF | 7 | 0,7480 | 3,6253 |
| Giai đoạn 2 / Feature | KNN | 6 | 0,7346 | 0,0186 |
| Giai đoạn 2 / UseFeature | KNN | 7 | 0,7273 | 0,0191 |

Các kết quả này mô tả một cách chia ngẫu nhiên cố định, không phải khuyến nghị đã được kiểm định độc lập.

## 4. Quy mô phòng thí nghiệm: kết quả theo giai đoạn và nhóm đầu vào

**Cách đọc các mục này** (áp dụng cho cả bốn mục):

- **GRA và SHAP.** GRA đo mức tương đồng của các chuỗi đã chuẩn hóa trong phạm vi nhóm; SHAP giải thích mô hình Random Forest dùng tất cả đầu vào. Đây là hai khái niệm "liên quan" khác nhau, và không cái nào chứng minh tác động nhân quả.
- **Bảng theo số đầu vào.** Hàng *k* dùng *k* đầu vào đầu tiên theo thứ tự GRA. Giá trị in đậm là tiền tố tốt nhất quan sát được của mỗi mô hình trên tập kiểm tra dùng lại. MSE tính bằng (L/L/d)² sau khi đổi ngược thang đo, càng thấp càng tốt. Nhiều đầu vào hơn không nhất thiết cho điểm tốt hơn.
- **Biểu đồ phân tán, cột R² và dòng thời gian 3D khi dùng tất cả đầu vào.** Các biểu đồ này dùng **tất cả** đầu vào được đánh dấu cho mọi mô hình, nên điểm số của chúng bằng **hàng cuối** của bảng R², không nhất thiết bằng giá trị lớn nhất in đậm. Trong biểu đồ phân tán, điểm xám là quan sát kiểm tra và đường đỏ là đường hồi quy tuyến tính mang tính mô tả; R²/MSE chấm điểm dự đoán gốc, đường đỏ không hiệu chỉnh lại dự đoán. Dòng thời gian 3D (xanh là giá trị đo, đỏ là dự đoán) dùng mô hình có MSE kiểm tra thấp nhất khi dùng tất cả đầu vào, một lựa chọn mang tính mô tả. Nó bao gồm cả dòng huấn luyện và kiểm tra, nên không phải dự báo tương lai độc lập.
- **Biểu đồ theo biến.** Chỉ các cặp đầu vào/sản lượng quan sát thật. Đường OLS màu đỏ và dải xanh lá tùy chọn (khoảng tứ phân vị của đầu vào trong nhóm một phần tư sản lượng cao nhất) mang tính mô tả, không phải giá trị tối ưu đã được kiểm chứng.

### 4.1 Giai đoạn 1 — Feature

**Biến đáp ứng:** tốc độ sinh hydro. **Số đầu vào:** 5. **Số dòng chung:** 78; huấn luyện/kiểm tra: 62/16.

**Thứ tự thêm đầu vào (GRA):** H₂ content → pH → Residual COD → CO₂ content → Residual sugar.

![Hydrogen production rate GRA](results/feature_groups/lab_scale/1st_stage/Feature/gra_ranking.png)

![Hydrogen production rate SHAP](results/feature_groups/lab_scale/1st_stage/Feature/shap_beeswarm.png)

Độ nhạy GRA: [CSV](results/feature_groups/lab_scale/1st_stage/Feature/gra_sensitivity.csv). Cả hai cách tiền xử lý GRA cho cùng một thứ tự.

![Hydrogen production rate R² table](results/feature_groups/lab_scale/1st_stage/Feature/r2_table.png)

![Hydrogen production rate MSE table](results/feature_groups/lab_scale/1st_stage/Feature/mse_table.png)

Bảng: [CSV R²](results/feature_groups/lab_scale/1st_stage/Feature/r2_table.csv) · [CSV MSE](results/feature_groups/lab_scale/1st_stage/Feature/mse_table.csv) · [mọi bản ghi theo tiền tố](results/feature_groups/lab_scale/1st_stage/Feature/feature_count_metrics.csv). Đường cong: [R² theo số đầu vào](results/feature_groups/lab_scale/1st_stage/Feature/r2_vs_feature_count.png) · [MSE theo số đầu vào](results/feature_groups/lab_scale/1st_stage/Feature/mse_vs_feature_count.png).

| Mô hình | R² kiểm tra (tất cả đầu vào) | MSE kiểm tra (tất cả đầu vào) | Tiền tố tốt nhất quan sát được (R²) | Biểu đồ phân tán |
|---|---:|---:|---|---|
| SVM | 0,8149 | 2,6631 | k = 5 (0,8149) | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/SVM_predicted_vs_measured.png) |
| DT | 0,6113 | 5,5917 | k = 4 (0,9477) | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/DT_predicted_vs_measured.png) |
| RF | 0,7913 | 3,0021 | k = 5 (0,7913) | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/RF_predicted_vs_measured.png) |
| XGBoost | 0,7674 | 3,3461 | k = 4 (0,8761) | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/XGBoost_predicted_vs_measured.png) |
| KNN | 0,8200 | 2,5901 | k = 5 (0,8200) | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/KNN_predicted_vs_measured.png) |

![KNN measured versus predicted Hydrogen production rate](results/feature_groups/lab_scale/1st_stage/Feature/KNN_predicted_vs_measured.png)

![Hydrogen production rate all-input R² comparison](results/feature_groups/lab_scale/1st_stage/Feature/r2_model_comparison.png)

![Hydrogen production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/1st_stage/Feature/production_timeline_3d.png)

Dòng thời gian 3D dùng **KNN**, mô hình có MSE kiểm tra thấp nhất khi dùng tất cả đầu vào. [CSV dự đoán](results/feature_groups/lab_scale/1st_stage/Feature/predictions_all_features.csv) · [chỉ số và đường khớp khi dùng tất cả đầu vào](results/feature_groups/lab_scale/1st_stage/Feature/all_feature_model_metrics.csv).

| Biến | Số cặp quan sát | Biểu đồ |
|---|---:|---|
| H₂ content | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/variable_D_hydrogen_content.png) |
| CO₂ content | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/variable_H_carbon_dioxide_content.png) |
| pH | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/variable_K_ph.png) |
| Residual sugar | 35 | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/variable_V_residual_total_sugar.png) |
| Residual COD | 35 | [Mở](results/feature_groups/lab_scale/1st_stage/Feature/variable_Z_residual_cod.png) |

### 4.2 Giai đoạn 1 — UseFeature

**Biến đáp ứng:** tốc độ sinh hydro. **Số đầu vào:** 7. **Số dòng chung:** 78; huấn luyện/kiểm tra: 62/16.

**Thứ tự thêm đầu vào (GRA):** Sugar → COD → ΔpH1 → ΔH₂ content → ΔORP → ΔCO₂ content → ΔpH2.

![Hydrogen production rate GRA](results/feature_groups/lab_scale/1st_stage/UseFeature/gra_ranking.png)

![Hydrogen production rate SHAP](results/feature_groups/lab_scale/1st_stage/UseFeature/shap_beeswarm.png)

Độ nhạy GRA: [CSV](results/feature_groups/lab_scale/1st_stage/UseFeature/gra_sensitivity.csv). **Nhạy với tiền xử lý:** khi chỉ dùng min–max, Sugar tụt từ hạng 1 xuống hạng 7 và COD lên hạng 1 (Spearman 0,14).

![Hydrogen production rate R² table](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_table.png)

![Hydrogen production rate MSE table](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_table.png)

Bảng: [CSV R²](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_table.csv) · [CSV MSE](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_table.csv) · [mọi bản ghi theo tiền tố](results/feature_groups/lab_scale/1st_stage/UseFeature/feature_count_metrics.csv). Đường cong: [R² theo số đầu vào](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_vs_feature_count.png) · [MSE theo số đầu vào](results/feature_groups/lab_scale/1st_stage/UseFeature/mse_vs_feature_count.png).

| Mô hình | R² kiểm tra (tất cả đầu vào) | MSE kiểm tra (tất cả đầu vào) | Tiền tố tốt nhất quan sát được (R²) | Biểu đồ phân tán |
|---|---:|---:|---|---|
| SVM | 0,4616 | 7,7456 | k = 2 (0,7672) | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/SVM_predicted_vs_measured.png) |
| DT | 0,7053 | 4,2391 | k = 5 (0,8427) | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/DT_predicted_vs_measured.png) |
| RF | 0,7480 | 3,6253 | k = 2 (0,7713) | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/RF_predicted_vs_measured.png) |
| XGBoost | 0,6145 | 5,5462 | k = 5 (0,6995) | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/XGBoost_predicted_vs_measured.png) |
| KNN | 0,7031 | 4,2720 | k = 6 (0,7269) | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/KNN_predicted_vs_measured.png) |

![RF measured versus predicted Hydrogen production rate](results/feature_groups/lab_scale/1st_stage/UseFeature/RF_predicted_vs_measured.png)

![Hydrogen production rate all-input R² comparison](results/feature_groups/lab_scale/1st_stage/UseFeature/r2_model_comparison.png)

![Hydrogen production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/1st_stage/UseFeature/production_timeline_3d.png)

Dòng thời gian 3D dùng **RF**, mô hình có MSE kiểm tra thấp nhất khi dùng tất cả đầu vào. [CSV dự đoán](results/feature_groups/lab_scale/1st_stage/UseFeature/predictions_all_features.csv) · [chỉ số và đường khớp khi dùng tất cả đầu vào](results/feature_groups/lab_scale/1st_stage/UseFeature/all_feature_model_metrics.csv).

| Biến | Số cặp quan sát | Biểu đồ |
|---|---:|---|
| ΔH₂ content | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_E_daily_hydrogen_content_change.png) |
| ΔCO₂ content | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_I_daily_carbon_dioxide_content_change.png) |
| ΔpH1 | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_M_daily_ph_change_100.png) |
| ΔpH2 | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_O_reference_ph_deviation_100.png) |
| ΔORP | 78 | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_Q_daily_oxidation_reduction_potential_change_mv.png) |
| Sugar | 35 | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_W_total_sugar_removal.png) |
| COD | 35 | [Mở](results/feature_groups/lab_scale/1st_stage/UseFeature/variable_AA_cod_removal.png) |

### 4.3 Giai đoạn 2 — Feature

**Biến đáp ứng:** tốc độ sinh metan. **Số đầu vào:** 6. **Số dòng chung:** 79; huấn luyện/kiểm tra: 63/16.

**Thứ tự thêm đầu vào (GRA):** pH → CH₄ content → Residual sugar → Residual COD → ORP → H₂ content.

![Methane production rate GRA](results/feature_groups/lab_scale/2nd_stage/Feature/gra_ranking.png)

![Methane production rate SHAP](results/feature_groups/lab_scale/2nd_stage/Feature/shap_beeswarm.png)

Độ nhạy GRA: [CSV](results/feature_groups/lab_scale/2nd_stage/Feature/gra_sensitivity.csv). **Nhạy với tiền xử lý:** một đỉnh nhọn của H₂ content (ngày 3) làm mọi hệ số GRA dồn vào khoảng 0,961–0,990; khi chỉ dùng min–max, pH và CH₄ content đổi chỗ cho nhau. Residual COD (r = −0,85) xếp hạng thấp vì GRA bỏ qua dấu của quan hệ.

![Methane production rate R² table](results/feature_groups/lab_scale/2nd_stage/Feature/r2_table.png)

![Methane production rate MSE table](results/feature_groups/lab_scale/2nd_stage/Feature/mse_table.png)

Bảng: [CSV R²](results/feature_groups/lab_scale/2nd_stage/Feature/r2_table.csv) · [CSV MSE](results/feature_groups/lab_scale/2nd_stage/Feature/mse_table.csv) · [mọi bản ghi theo tiền tố](results/feature_groups/lab_scale/2nd_stage/Feature/feature_count_metrics.csv). Đường cong: [R² theo số đầu vào](results/feature_groups/lab_scale/2nd_stage/Feature/r2_vs_feature_count.png) · [MSE theo số đầu vào](results/feature_groups/lab_scale/2nd_stage/Feature/mse_vs_feature_count.png).

| Mô hình | R² kiểm tra (tất cả đầu vào) | MSE kiểm tra (tất cả đầu vào) | Tiền tố tốt nhất quan sát được (R²) | Biểu đồ phân tán |
|---|---:|---:|---|---|
| SVM | 0,6365 | 0,0254 | k = 3 (0,8045) | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/SVM_predicted_vs_measured.png) |
| DT | 0,5392 | 0,0322 | k = 5 (0,6089) | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/DT_predicted_vs_measured.png) |
| RF | 0,6888 | 0,0218 | k = 3 (0,8552) | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/RF_predicted_vs_measured.png) |
| XGBoost | 0,5494 | 0,0315 | k = 2 (0,7578) | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/XGBoost_predicted_vs_measured.png) |
| KNN | 0,7346 | 0,0186 | k = 4 (0,8473) | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/KNN_predicted_vs_measured.png) |

![KNN measured versus predicted Methane production rate](results/feature_groups/lab_scale/2nd_stage/Feature/KNN_predicted_vs_measured.png)

![Methane production rate all-input R² comparison](results/feature_groups/lab_scale/2nd_stage/Feature/r2_model_comparison.png)

![Methane production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/2nd_stage/Feature/production_timeline_3d.png)

Dòng thời gian 3D dùng **KNN**, mô hình có MSE kiểm tra thấp nhất khi dùng tất cả đầu vào. [CSV dự đoán](results/feature_groups/lab_scale/2nd_stage/Feature/predictions_all_features.csv) · [chỉ số và đường khớp khi dùng tất cả đầu vào](results/feature_groups/lab_scale/2nd_stage/Feature/all_feature_model_metrics.csv).

| Biến | Số cặp quan sát | Biểu đồ |
|---|---:|---|
| H₂ content | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/variable_D_hydrogen_content.png) |
| CH₄ content | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/variable_G_methane_content.png) |
| pH | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/variable_O_ph.png) |
| ORP | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/variable_T_oxidation_reduction_potential_mv.png) |
| Residual sugar | 35 | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/variable_Z_residual_total_sugar.png) |
| Residual COD | 35 | [Mở](results/feature_groups/lab_scale/2nd_stage/Feature/variable_AD_residual_cod.png) |

### 4.4 Giai đoạn 2 — UseFeature

**Biến đáp ứng:** tốc độ sinh metan. **Số đầu vào:** 7. **Số dòng chung:** 79; huấn luyện/kiểm tra: 63/16.

**Thứ tự thêm đầu vào (GRA):** COD → ΔH₂ content → ΔpH1 → ΔORP → ΔCH₄ content → Sugar → ΔpH2.

![Methane production rate GRA](results/feature_groups/lab_scale/2nd_stage/UseFeature/gra_ranking.png)

![Methane production rate SHAP](results/feature_groups/lab_scale/2nd_stage/UseFeature/shap_beeswarm.png)

Độ nhạy GRA: [CSV](results/feature_groups/lab_scale/2nd_stage/UseFeature/gra_sensitivity.csv). Khi chỉ dùng min–max, Sugar chuyển từ hạng 6 lên hạng 4 (Spearman 0,86).

![Methane production rate R² table](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_table.png)

![Methane production rate MSE table](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_table.png)

Bảng: [CSV R²](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_table.csv) · [CSV MSE](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_table.csv) · [mọi bản ghi theo tiền tố](results/feature_groups/lab_scale/2nd_stage/UseFeature/feature_count_metrics.csv). Đường cong: [R² theo số đầu vào](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_vs_feature_count.png) · [MSE theo số đầu vào](results/feature_groups/lab_scale/2nd_stage/UseFeature/mse_vs_feature_count.png).

| Mô hình | R² kiểm tra (tất cả đầu vào) | MSE kiểm tra (tất cả đầu vào) | Tiền tố tốt nhất quan sát được (R²) | Biểu đồ phân tán |
|---|---:|---:|---|---|
| SVM | 0,6740 | 0,0228 | k = 6 (0,7834) | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/SVM_predicted_vs_measured.png) |
| DT | 0,3148 | 0,0479 | k = 3 (0,5200) | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/DT_predicted_vs_measured.png) |
| RF | 0,7055 | 0,0206 | k = 6 (0,7080) | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/RF_predicted_vs_measured.png) |
| XGBoost | 0,5007 | 0,0349 | k = 6 (0,6736) | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/XGBoost_predicted_vs_measured.png) |
| KNN | 0,7273 | 0,0191 | k = 7 (0,7273) | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/KNN_predicted_vs_measured.png) |

![KNN measured versus predicted Methane production rate](results/feature_groups/lab_scale/2nd_stage/UseFeature/KNN_predicted_vs_measured.png)

![Methane production rate all-input R² comparison](results/feature_groups/lab_scale/2nd_stage/UseFeature/r2_model_comparison.png)

![Methane production rate experimental and predicted 3D timeline](results/feature_groups/lab_scale/2nd_stage/UseFeature/production_timeline_3d.png)

Dòng thời gian 3D dùng **KNN**, mô hình có MSE kiểm tra thấp nhất khi dùng tất cả đầu vào. [CSV dự đoán](results/feature_groups/lab_scale/2nd_stage/UseFeature/predictions_all_features.csv) · [chỉ số và đường khớp khi dùng tất cả đầu vào](results/feature_groups/lab_scale/2nd_stage/UseFeature/all_feature_model_metrics.csv).

| Biến | Số cặp quan sát | Biểu đồ |
|---|---:|---|
| ΔH₂ content | 76 | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_E_daily_hydrogen_content_change.png) |
| ΔCH₄ content | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_H_daily_methane_content_change.png) |
| ΔpH1 | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_Q_daily_ph_change_100.png) |
| ΔpH2 | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_S_reference_ph_deviation_100.png) |
| ΔORP | 79 | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_U_daily_oxidation_reduction_potential_change_mv.png) |
| Sugar | 35 | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_AA_total_sugar_removal.png) |
| COD | 35 | [Mở](results/feature_groups/lab_scale/2nd_stage/UseFeature/variable_AE_cod_removal.png) |

## 4b. Quy mô pilot (60 L + 550 L)

Các sheet pilot được phân tích bằng đúng mã nguồn và thiết lập như các sheet phòng thí nghiệm. Kết quả nằm trong `results/feature_groups/pilot_scale/<stage>/<group>/`, với cùng tên tệp như ở mục 4. **Hãy đọc mọi điểm số pilot với quy mô dữ liệu trong đầu:** 29 ngày, 15 ngày trong đó có phân tích, và tập kiểm tra ngẫu nhiên chỉ có **6 ngày** (ngày 8, 9, 12, 16, 22 và 27). Chỉ một ngày kiểm tra bất thường có thể làm R² dao động hơn 1.

| Giai đoạn / nhóm | Số đầu vào | Thứ tự GRA (min–max + chia trung bình) | \|SHAP\| trung bình lớn nhất (L/L/d) | Mức đồng thuận với GRA chỉ dùng min–max | Mô hình có MSE thấp nhất khi dùng tất cả đầu vào (R² kiểm tra, MSE) |
|---|---:|---|---|---:|---|
| Giai đoạn 1 / Feature | 5 | pH 0,908 > H₂ content 0,869 > ORP 0,847 > Residual COD 0,822 > Residual sugar 0,817 | Residual COD 0,47, pH 0,30, Residual sugar 0,19 | 1,00 | RF (0,78, 0,28) |
| Giai đoạn 1 / UseFeature | 6 | ΔpH1 0,745 > Sugar 0,737 > COD 0,715 > ΔH₂ 0,700 > ΔORP 0,698 > ΔpH2 0,590 | COD 0,40, ΔpH2 0,37, Sugar 0,16 | −0,26 | RF (0,58, 0,55) |
| Giai đoạn 2 / Feature | 9 | pH 0,890 > CH₄ content 0,859 > ΔORP 0,835 > ΔCH₄ 0,824 > ΔpH1 0,808 > ORP 0,778 > Residual sugar 0,766 > Residual COD 0,702 > ΔpH2 0,639 | pH 0,13, ΔpH2 0,06 | 0,98 | KNN (0,41, 0,011) |
| Giai đoạn 2 / UseFeature | 2 | COD 0,796 > Sugar 0,758 | COD 0,14, Sugar 0,04 | — (2 đầu vào) | SVM (0,65, 0,0064) |

Tệp theo nhóm: [Giai đoạn 1 Feature](results/feature_groups/pilot_scale/1st_stage/Feature/) · [Giai đoạn 1 UseFeature](results/feature_groups/pilot_scale/1st_stage/UseFeature/) · [Giai đoạn 2 Feature](results/feature_groups/pilot_scale/2nd_stage/Feature/) · [Giai đoạn 2 UseFeature](results/feature_groups/pilot_scale/2nd_stage/UseFeature/). Mỗi thư mục có `gra_ranking.png`, `shap_beeswarm.png`, `r2_table.csv`, `mse_table.csv`, năm biểu đồ phân tán dự đoán, `production_timeline_3d.png` và một tệp `variable_*.png` cho mỗi đầu vào.

**Kết quả pilot cho thấy điều gì**

- **Giai đoạn 1 (hydro).** Ở quy mô pilot, **pH xếp hạng nhất theo GRA, còn Residual COD và pH có SHAP lớn nhất**. Ở quy mô phòng thí nghiệm, H₂ content và Residual sugar chiếm ưu thế. H₂ content ở pilot dao động trong một khoảng hẹp hơn (31–52 %, so với 17–56 % ở phòng thí nghiệm), nên giải thích được ít hơn sự thay đổi HPR từ ngày này sang ngày khác. RF dùng cả năm đầu vào Feature đạt R² kiểm tra 0,78, nhưng chỉ trên 6 ngày kiểm tra.
- **Giai đoạn 2 (metan), nhóm Feature.** Mọi mô hình với 1 đến 9 đầu vào đều có R² kiểm tra âm, trừ SVM và KNN với 8–9 đầu vào (tốt nhất 0,41). Sáu ngày kiểm tra bao gồm ngày 9 (MPR 0,87, giá trị cao nhất của lần chạy, một ngày trước khi phát hiện rò rỉ khí ở bể metan) và ngày 16 (sụt xuống 0,47). Cả hai đều nằm ngoài những gì 23 ngày huấn luyện có thể dạy cho mô hình. **Các mô hình Feature giai đoạn 2 ở pilot không dự đoán MPR một cách tin cậy.**
- **Giai đoạn 2, nhóm UseFeature.** Nhóm này chỉ có hai phần trăm loại bỏ, vì sheet pilot đánh dấu các thay đổi hằng ngày là `Feature`. SVM đạt R² 0,65 trên 6 ngày kiểm tra với hai đầu vào này. |SHAP| trung bình của COD removal gấp ba lần của Sugar removal.
- **Cách tiền xử lý GRA lại có ảnh hưởng.** Ở UseFeature giai đoạn 1, thứ tự khi chỉ dùng min–max không khớp với thứ tự được báo cáo (Spearman −0,26), giống như nhóm UseFeature giai đoạn 1 ở phòng thí nghiệm (0,14). Ở đây cũng vậy, các đường cong theo tiền tố không phải là một thứ tự "quan trọng nhất trước" ổn định.
- **Hai quy mô không thống nhất về thứ tự đầu vào.** Các đầu vào chung xếp hạng khác nhau theo GRA và SHAP ở hai quy mô; xem phần so sánh phòng thí nghiệm và pilot trong [SENSOR_DESIGN_VI.md](SENSOR_DESIGN_VI.md#quy-mô-phòng-thí-nghiệm-và-quy-mô-pilot). Vì vậy, mọi thứ hạng đầu vào từ một lần chạy 29 ngày chỉ là giả thuyết, không phải kết quả có thể chuyển sang nơi khác.

## 5. Hạn chế của các kết quả này

**Hồi cứu, không phải dự báo.** Nội suy toàn chuỗi có thể dùng một phân tích sau để lấp một khoảng trống trước đó, và GRA được tính trên tất cả các chuỗi được giữ lại trước khi chia dữ liệu. Bộ chuẩn hóa của mỗi mô hình chỉ khớp trên dòng huấn luyện, nhưng quy trình vẫn không phải là một đánh giá theo thời gian không bị ảnh hưởng. Việc dùng lại cùng một tập kiểm tra ngẫu nhiên để xem xét nhiều tiền tố và để chọn mô hình hiển thị càng hạn chế thêm mọi khẳng định về lựa chọn.

**Thứ tự GRA không bền vững trên dữ liệu này** (`gra_sensitivity.csv`). Việc chia chuỗi min–max cho giá trị trung bình khiến một đỉnh nhọn của H₂ content ở giai đoạn 2 đặt Δmax ≈ 97 × chênh lệch trung vị. Điều đó dồn mọi hệ số GRA của Feature giai đoạn 2 vào khoảng 0,961–0,990. Ở UseFeature giai đoạn 1, thứ tự khi chỉ dùng min–max hầu như không khớp với thứ tự được báo cáo (Spearman 0,14; Sugar chuyển từ hạng 1 xuống hạng 7). GRA theo Deng cũng bỏ qua chiều của quan hệ. Residual COD, liên hệ mạnh nhất ở giai đoạn 2 (r = −0,85), chỉ xếp hạng 4 trên 6, và phần bù của nó COD = 100 − Residual COD lại nhận một hệ số khác. Không nên đọc các đường cong theo tiền tố của những nhóm này như một thứ tự "quan trọng nhất trước" ổn định.

**Các đầu vào liên kết với nhau.** Một khẳng định về số phép đo tối thiểu cần gộp các đại lượng được tính ra từ cùng một phép đo. pH, ΔpH1 và độ lệch so với pH tham chiếu dùng chung phép đo pH; tỷ lệ khí và thay đổi của chúng dùng chung phép đo khí; phần trăm còn lại và phần trăm loại bỏ là phần bù của nhau. SHAP không thể cho thấy việc điều chỉnh độc lập các đầu vào liên kết đại số với nhau sẽ gây ra thay đổi mong muốn. Thành phần khí cũng nằm trong công thức định nghĩa biến đáp ứng sản lượng.

**Tập quan sát pilot nhỏ.** Lần chạy pilot có 29 ngày và tập kiểm tra ngẫu nhiên 6 ngày. Điểm số của nó có độ bất định rất lớn, và các đường cong theo tiền tố còn nhiễu hơn nữa.

**Sản lượng giai đoạn 2 trong tương lai** là một câu hỏi khác, được trả lời bằng kiểm định theo trình tự thời gian trong [COUPLED_TIMESERIES_VI.md](COUPLED_TIMESERIES_VI.md). Điểm số trên cùng quan sát ở trang này không thể trả lời câu hỏi đó.

## 6. Báo cáo kết quả

Hãy dùng các biểu đồ và tệp CSV trên trang này, không dùng số liệu từ bài báo tham khảo hay từ các thư mục kết quả cũ. Báo cáo đường dẫn/hash của nguồn, số giá trị đo được so với số giá trị điền khuyết, nhãn bị loại do có ghi chú, đơn vị của biến mục tiêu, cách chia ngẫu nhiên, cách tiền xử lý GRA và độ nhạy của nó, tham số mô hình, thành phần của từng tiền tố và hạn chế do dùng lại tập kiểm tra. Một mô tả trung thực là "so sánh mô hình hồi cứu, xếp hạng theo GRA, cho tốc độ sinh hydro và metan đo được." Chỉ dùng các cụm từ "dự báo tương lai", "giá trị tối ưu đã kiểm định" và "tập cảm biến tối thiểu" cho các thí nghiệm được thiết kế riêng và đã được xác nhận.

Thông tin nguồn gốc nội bộ (`analysis.json`, `machine_learning.json`, mô hình RF dùng để giải thích) nằm trong `.analysis/feature_groups/<scale>/<stage>/<group>/`. Với sheet pilot giai đoạn 1, nó còn liệt kê `header_corrections` (sửa tiêu đề CH4 → H2). Thông tin này ghi lại hash của nguồn, các dòng được dùng, các dòng bị loại, thiết lập mô hình, kiểm tra SHAP, điểm số theo tiền tố và chẩn đoán độ nhạy GRA.
