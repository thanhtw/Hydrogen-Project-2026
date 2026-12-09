# Thiết kế cảm biến và khoảng giá trị vận hành cho lần chạy tiếp theo

*Bản dịch tiếng Việt của [SENSOR_DESIGN.md](SENSOR_DESIGN.md). Tên biến, tên tệp và nhãn trong biểu đồ được giữ nguyên tiếng Anh để khớp với kết quả. Số thập phân dùng dấu phẩy (ví dụ 0,83).*

**Ký hiệu dùng trong tài liệu**

| Ký hiệu | Ý nghĩa |
|---|---|
| S1 / S2 | Giai đoạn 1 (bể sinh H₂) / giai đoạn 2 (bể sinh CH₄) |
| HPR | Tốc độ sinh hydro (Hydrogen production rate), L/L/d |
| MPR | Tốc độ sinh metan (Methane production rate), L/L/d |
| HRT | Thời gian lưu thủy lực |
| Molasses | Tỷ lệ rỉ đường trong nguồn cấp |
| COD removal / Sugar removal | Phần trăm COD / đường tổng được loại bỏ (không phải nồng độ) |
| Soft sensor | "Cảm biến mềm": mô hình ước lượng một chỉ tiêu khó đo từ các tín hiệu đo online dễ có |

## Mục đích và trả lời ngắn

Thí nghiệm tiếp theo sẽ thử nghiệm một cảm biến hoặc cách đo mới, cùng với các giá trị vận hành được chọn trước. Phân tích này dùng lần chạy hiện tại để quyết định **cần đo gì** và **nên thử những giá trị nào**. Nó trả lời ba câu hỏi:

| Câu hỏi | Trả lời ngắn từ lần chạy hiện tại |
|---|---|
| **A.** Các cảm biến online hiện có có thay thế được các phép phân tích COD/đường chậm trong phòng thí nghiệm không? | **Không.** Với cả 6 chỉ tiêu, không có ước lượng soft sensor nào tốt hơn việc dùng lại kết quả phòng thí nghiệm gần nhất (cũ khoảng 2 ngày). Các cảm biến hiện tại không "nhìn thấy" tải hữu cơ đi ra khỏi giai đoạn 1, nên cần một điểm đo online riêng cho nó. |
| **B.** Giá trị nào của từng biến đi cùng sản lượng H₂ (HPR) hoặc CH₄ (MPR) cao? | Rất ít liên hệ còn đứng vững khi xét trong cùng một điều kiện vận hành. Rõ nhất là **ORP giai đoạn 1** (càng âm → càng nhiều H₂), **độ đậm đặc của nguồn cấp giai đoạn 1** (nhiều đường/COD đầu vào hơn → nhiều H₂ hơn) và, ở mức yếu, **ORP giai đoạn 2**. Nhiều "khoảng tốt" tính trên toàn bộ lần chạy, ví dụ COD removal và pH giai đoạn 2 cao, chỉ phản ánh xu hướng tăng dần của lần chạy. |
| **C.** Điều gì xảy ra khi người vận hành thay đổi một thông số? | HPR cao nhất ở **60 % rỉ đường với pH giai đoạn 1 ≈ 6** (8,6 L/L/d). HPR giảm 84 % khi **sự cố đường cấp liệu** xảy ra (ngày 66) và vẫn thấp sau khi **chuyển sang pH 5,5** (ngày 69), nhưng hai sự kiện này chồng lên nhau. MPR cao nhất trong giai đoạn cuối này (1,21 L/L/d). |

Về vai trò của xếp hạng GRA và SHAP trong hồ sơ sáng chế, xem [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md).

**Phân tích này chứng minh được gì.** Đây là **giả thuyết cho các thí nghiệm có thiết kế, chưa phải giá trị vận hành đã được chứng minh**. Bằng chứng chỉ gồm một lần chạy bể phản ứng, 81 ngày và 35 ngày có phân tích phòng thí nghiệm. Mỗi thay đổi vận hành chỉ xảy ra một lần và lẫn với yếu tố thời gian. Một yêu cầu bảo hộ sáng chế cần các thí nghiệm có đối chứng được liệt kê trong mục [Giả thuyết cần kiểm tra](#giả-thuyết-cần-kiểm-tra-trong-lần-chạy-tiếp-theo).

## Cách chạy và kết quả đầu ra

```bash
python -m hydrogen_gra.pipeline                       # chạy cả ba bước (khoảng 75 giây)
python -m hydrogen_gra.pipeline --only sensor_design  # chỉ chạy bước này (khoảng 15 giây)
python -m hydrogen_gra.sensor_design --data Data/Data.xlsx
```

Kết quả được ghi vào [results/sensor_design/](results/sensor_design/): 13 tệp PNG, 8 tệp CSV và `provenance.json`.

## Dữ liệu và các giai đoạn vận hành

Chỉ dùng các giá trị đo thực tế. Kết quả phân tích phòng thí nghiệm không được nội suy, nên mỗi chỉ tiêu có 35 ngày quan sát. Ngày 58 của giai đoạn 1 có ghi chú lỗi (ống thoát khí chưa được nối), nên HPR và lưu lượng biogas của ngày đó được đặt là thiếu dữ liệu. [measurement_inventory.csv](results/sensor_design/measurement_inventory.csv) phân loại mọi biến thành:

- **đo online** (hằng ngày: pH, ORP, thành phần khí, lưu lượng biogas, sản lượng);
- **phân tích phòng thí nghiệm** (COD/đường, khoảng 2 ngày một lần);
- **thông số vận hành** (tỷ lệ rỉ đường, HRT giai đoạn 2).

Các giai đoạn vận hành được lấy từ phần ghi chú trong tệp Excel. Khi chạy, chương trình kiểm tra rằng mỗi ghi chú thực sự có mặt ở đúng ngày của nó.

| Giai đoạn | Ngày | Ghi chú (sheet) | Rỉ đường | pH S1 | HRT S2 |
|---|---|---|---:|---:|---:|
| Khởi động | 0–12 | 啟槽, khởi động bể (S1) | 0 % | 6,0 | 60 h |
| HRT S2 144 h | 13–19 | 減緩HRT, giảm tốc độ HRT (S2) | 0 → 20 % từ ngày 15 | 6,0 | 144 h |
| 20 % rỉ đường | 20–36 | 恢復HRT, khôi phục HRT (S2) | 20 % | 5,8 | 64 h |
| 40 % rỉ đường | 37–50 | 40%糖蜜 (S1) | 40 % | 6,0 | 64 h |
| 60 %, pH ≈ 6 | 51–65 | 60%糖蜜 (S1) | 60 % | 6,0 | 64 h |
| Sự cố đường cấp liệu | 66–68 | 進料管發現些許氣泡 / 更換進料管線, có bọt khí trong ống cấp liệu / thay ống cấp liệu (S1, ngày 65 và 67) | 60 % | 6,0 | 64 h |
| 60 %, pH 5,5 | 69–80 | pH改5.5, đổi pH thành 5,5 (S1) | 60 % | 5,5 | 64 h |

![Sản lượng qua các giai đoạn vận hành](results/sensor_design/operating_periods_timeline.png)

## A. Cảm biến online có thay thế được phân tích phòng thí nghiệm không? (soft sensor)

**Ý tưởng.** COD và đường mô tả tải hữu cơ được chuyển từ giai đoạn 1 sang giai đoạn 2. Phân tích chuỗi thời gian kết hợp trước đó cho thấy đây là mối liên hệ hằng ngày mạnh nhất giữa hai giai đoạn: outlet COD giai đoạn 1 và COD removal giai đoạn 2 thay đổi cùng nhau (r = +0,83). Tuy nhiên, các phép phân tích này chậm và thưa. Nếu các tín hiệu online rẻ tiền ước lượng được chúng, sẽ không cần cảm biến mới.

**Phương pháp.** Với mỗi chỉ tiêu, mô hình Ridge và Random Forest ước lượng giá trị từ các số đo online cùng ngày của cả hai giai đoạn: pH, ORP, thành phần khí, lưu lượng biogas, HPR và MPR. Tỷ lệ rỉ đường và HRT giai đoạn 2 cũng là đầu vào. Mô hình được kiểm tra theo hai cách:

- **Giai đoạn vận hành chưa thấy**: hiệu chỉnh trên tất cả các giai đoạn khác, rồi ước lượng giai đoạn bị để riêng ra. Câu hỏi ở đây là ước lượng có áp dụng được cho một điều kiện mới không.
- **Sau ngày 65**: hiệu chỉnh trên các ngày ≤ 65, rồi ước lượng các ngày sau. Đây là phép thử gần với triển khai thực tế nhất.

Mốc so sánh là **dùng lại kết quả phòng thí nghiệm gần nhất**, tức là những gì người vận hành đã biết hôm nay khi chưa có soft sensor. Tất cả phương pháp được chấm điểm trên cùng các ngày có phân tích.

**Kết quả.** Biểu đồ thể hiện sai số của từng soft sensor chia cho sai số của mốc so sánh (tỷ số MAE), nên giá trị dưới 1 nghĩa là soft sensor tốt hơn. **Mọi tỷ số đều lớn hơn 1.**

| Chỉ tiêu | Giai đoạn chưa thấy | Sau ngày 65 |
|---|---:|---:|
| S1 Outlet sugar | 3,63 | 3,33 |
| S1 Sugar removal | 3,58 | 3,19 |
| S1 Outlet COD | 1,59 | 2,36 |
| S1 COD removal | 1,23 | 4,60 |
| S2 Outlet COD | 3,01 | 5,86 |
| S2 COD removal | 1,97 | 6,56 |

(Lấy kết quả tốt hơn giữa Ridge và Random Forest. Khi bỏ rỉ đường và HRT khỏi đầu vào, các tỷ số tốt nhất vẫn như cũ: 1,23 và 2,38. Xem cột `inputs` trong `soft_sensor_scores.csv`.)

![Hiệu năng soft sensor](results/sensor_design/soft_sensor_performance.png)

**Cách đọc các biểu đồ theo thời gian** (`soft_sensor_<assay>.png`, ví dụ S1 Outlet COD bên dưới). Màu đen là kết quả phòng thí nghiệm, màu xanh là ước lượng của soft sensor khi giai đoạn đó bị để riêng ra, và nét đứt màu xám là kết quả phòng thí nghiệm gần nhất. Ước lượng chỉ dao động quanh giá trị trung bình (≈ 20 g/L). Nó bỏ lỡ các giá trị lúc khởi động (24–27 g/L) và bước nhảy lên ≈ 22,7 g/L sau ngày 70. Kết quả phòng thí nghiệm gần nhất theo được cả hai.

![Soft sensor S1 Outlet COD](results/sensor_design/soft_sensor_s1_outlet_cod.png)

**Ý nghĩa cho thiết kế cảm biến.** Trong hệ thống này, tải hữu cơ chuyển giữa hai giai đoạn không suy ra được từ pH, ORP, thành phần khí hay lưu lượng khí. Muốn theo dõi nó theo thời gian thực thì phải **đo trực tiếp**, ví dụ bằng một thiết bị đo COD hoặc tải hữu cơ online ở đầu ra giai đoạn 1 / đầu vào giai đoạn 2. Đây là lập luận rõ ràng nhất từ dữ liệu này cho một điểm đo mới. Phân tích này chưa cho thấy phép đo online đó có cải thiện việc điều khiển hay không; điều đó phải được kiểm tra trong lần chạy tiếp theo.

## B. Giá trị nào đi cùng sản lượng cao? (khoảng giá trị tốt)

**Phương pháp.** Với mỗi mục tiêu (HPR, MPR) và mỗi biến, dùng số liệu cùng ngày:

1. **Ngày sản lượng cao** là 25 % số ngày có sản lượng cao nhất. Dải tô màu trong `good_range_values_*.png` là nửa giữa (từ phân vị 25 đến 75) các giá trị của biến trong những ngày đó. Đây là mô tả, không phải giá trị tối ưu.
2. **Liên hệ trên toàn lần chạy**: tương quan Spearman trên tất cả các ngày. Nó bao gồm cả các xu hướng chậm của lần chạy: MPR tăng gần như liên tục, và 81–89 % số ngày MPR cao rơi vào sau ngày 50.
3. **Liên hệ trong từng giai đoạn**: cùng phép tương quan đó, nhưng sau khi trừ giá trị trung bình của từng giai đoạn vận hành khỏi cả hai chuỗi. Câu hỏi ở đây là: *trong cùng một điều kiện vận hành*, những ngày biến có giá trị cao hơn có sản lượng cao hơn không. Khoảng tin cậy 95 % được tính bằng bootstrap theo khối (khối 3 ngày, giữ trong cùng giai đoạn).

**Mức độ bằng chứng** (tiêu đề từng ô trong biểu đồ và cột `evidence` trong CSV; nhãn trong biểu đồ giữ nguyên tiếng Anh):

| Mức | Quy tắc | Ý nghĩa |
|---|---|---|
| Candidate: holds within periods (Ứng viên) | Khoảng tin cậy trong giai đoạn không chứa 0, cùng dấu với toàn lần chạy | Đáng thử nghiệm như một chỉ báo vận hành |
| Holds within periods; opposite to whole-run trend (Ngược xu hướng) | Khoảng tin cậy trong giai đoạn không chứa 0, ngược dấu | Tương quan trên toàn lần chạy là do xu hướng; chiều trong từng giai đoạn mới là chiều cần quan tâm |
| Trend only (Chỉ là xu hướng) | \|ρ\| toàn lần chạy ≥ 0,4, khoảng tin cậy trong giai đoạn chứa 0 | Biến đổi theo xu hướng của lần chạy, không theo từng ngày. **Không** dùng làm giá trị đặt |
| Weak (Yếu) | Không thuộc các trường hợp trên | Không có tín hiệu dùng được |
| Part of the production calculation (Nằm trong công thức tính sản lượng) | Hàm lượng H₂ / CH₄ | Sản lượng = lưu lượng khí × hàm lượng, nên đây không phải một lời giải thích độc lập |

### Sản lượng hydro (giai đoạn 1)

| Biến | ρ trong giai đoạn (khoảng 95 %) | ρ toàn lần chạy | Mức | Chiều cần thử nghiệm |
|---|---:|---:|---|---|
| **S1 ORP** | −0,41 (−0,59 đến −0,11) | −0,39 | Ứng viên | ORP càng âm ↔ càng nhiều H₂ |
| S1 CO₂ content | −0,50 (−0,66 đến −0,34) | −0,57 | Ứng viên | Phản chiếu của hàm lượng H₂ (tỷ phần khí; H₂ + CO₂ ≈ 88 %) |
| **S1 Inlet sugar** | +0,39 (+0,22 đến +0,67) | +0,14 | Ứng viên | Nguồn cấp đậm đặc hơn ↔ nhiều H₂ hơn |
| S1 Inlet COD | +0,28 (+0,08 đến +0,47) | +0,17 | Ứng viên | Giống inlet sugar |
| S1 COD removal | +0,32 (+0,05 đến +0,50) | +0,53 | Ứng viên | Chuyển hóa COD nhiều hơn ↔ nhiều H₂ hơn |
| S1 Outlet sugar | +0,41 (+0,19 đến +0,51) | −0,17 | Ngược xu hướng | Đi theo inlet sugar: nguồn cấp đậm đặc hơn để lại nhiều đường hơn *và* cho nhiều H₂ hơn |
| S1 Sugar removal | −0,27 (−0,36 đến −0,05) | +0,26 | Ngược xu hướng | Cùng cách giải thích |
| S1 pH | +0,09 (−0,07 đến +0,33) | +0,39 | Yếu | Không có tín hiệu theo ngày khi giữ nguyên một mức pH; xem phần C về việc đổi giá trị pH đặt |
| S1 Outlet COD | −0,09 (−0,30 đến +0,17) | −0,25 | Yếu | — |

![Liên hệ với HPR](results/sensor_design/good_range_association_HPR.png)

### Sản lượng metan (giai đoạn 2)

| Biến | ρ trong giai đoạn (khoảng 95 %) | ρ toàn lần chạy | Mức | Chiều cần thử nghiệm |
|---|---:|---:|---|---|
| **S2 ORP** | −0,24 (−0,53 đến −0,06) | −0,80 | Ứng viên (yếu) | ORP càng âm ↔ càng nhiều CH₄. Dải của ngày MPR cao: −536 đến −533 mV; trung vị các ngày khác: −517 mV |
| S2 CO₂ content | +0,36 (+0,23 đến +0,51) | +0,03 | Ứng viên | Tỷ phần CO₂ cao hơn vào những ngày sinh nhiều khí; một hiệu ứng thành phần khí |
| S2 Sugar removal | −0,21 (−0,42 đến −0,02) | −0,13 | Ứng viên (yếu) | — |
| **HPR (cùng ngày)** | +0,26 (+0,03 đến +0,47) | −0,31 | Ngược xu hướng | Trong cùng một điều kiện, cả hai giai đoạn đều sinh nhiều khí hơn vào cùng những ngày. Giá trị âm trên toàn lần chạy đến từ giai đoạn pH 5,5 (HPR thấp, MPR cao) |
| S2 COD removal | +0,32 (−0,03 đến +0,51) | +0,86 | Chỉ là xu hướng | Dải 76–89 % của ngày MPR cao phản ánh giai đoạn cuối, không phải mục tiêu cần nhắm tới |
| S2 Outlet COD | −0,30 (−0,52 đến +0,04) | −0,86 | Chỉ là xu hướng | Như trên |
| S2 pH | +0,12 (−0,10 đến +0,38) | +0,72 | Chỉ là xu hướng | Như trên |
| S1 Outlet COD / sugar, S1 pH | \|ρ\| ≤ 0,29, khoảng tin cậy chứa 0 | | Yếu | Giá trị giai đoạn 1 cùng ngày; ảnh hưởng có độ trễ được xét trong [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md) |

![Liên hệ với MPR](results/sensor_design/good_range_association_MPR.png)

**Cách đọc biểu đồ liên hệ.** Vòng tròn rỗng màu xám là tương quan trên toàn lần chạy; chấm đặc màu xanh có thanh là tương quan trong từng giai đoạn và khoảng tin cậy của nó. **Khoảng cách lớn giữa vòng rỗng và chấm đặc** nghĩa là tương quan trên toàn lần chạy đến từ xu hướng giữa các giai đoạn vận hành. COD removal, outlet COD và pH giai đoạn 2 là các ví dụ rõ ràng. Chỉ những chấm đặc có thanh không cắt qua 0 mới dùng được.

**Cách đọc biểu đồ giá trị** (`good_range_values_HPR.png`, `good_range_values_MPR.png`). Mỗi ô vẽ một biến (trục x) theo sản lượng (trục y). Các điểm có màu là những ngày thuộc 25 % sản lượng cao nhất, và dải tô màu là nửa giữa các giá trị của chúng. Tiêu đề ô cho biết mức độ bằng chứng, nên chỉ đọc dải giá trị ở những ô có tiêu đề "Candidate".

![Khoảng giá trị với MPR](results/sensor_design/good_range_values_MPR.png)

## C. Điều gì xảy ra ở mỗi lần thay đổi vận hành?

[operating_periods.csv](results/sensor_design/operating_periods.csv) cho sản lượng trung bình của từng giai đoạn, kèm khoảng tin cậy 95 % bằng bootstrap theo khối:

| Giai đoạn | HPR (L/L/d) | MPR (L/L/d) |
|---|---|---|
| Khởi động, 0 % | 6,74 (4,44–9,00) | 0,49 (0,34–0,65) |
| HRT S2 144 h | 8,98 (5,27–13,58) | **0,22** (0,16–0,34) |
| 20 % rỉ đường | 6,02 (4,75–7,27) | 0,78 (0,66–0,91) |
| 40 % rỉ đường | 6,66 (6,28–7,01) | 0,93 (0,85–0,99) |
| **60 %, pH S1 ≈ 6** | **8,61** (8,26–9,13) | 0,92 (0,84–0,98) |
| Sự cố đường cấp liệu | 2,06 (3 ngày) | 1,07 (3 ngày) |
| 60 %, pH S1 5,5 | **1,52** (1,19–1,91) | **1,21** (1,14–1,30) |

[operating_change_effects.csv](results/sensor_design/operating_change_effects.csv) so sánh 5 ngày sau mỗi thay đổi với 5 ngày trước đó:

![Tác động của các thay đổi vận hành](results/sensor_design/operating_change_effects.png)

| Thay đổi | Thay đổi HPR | Thay đổi MPR | Lưu ý |
|---|---|---|---|
| HRT S2 60 → 144 h (ngày 13) | — | −0,03 (−0,07 đến +0,10) | MPR đã giảm từ trước (0,85 ngày 3 → 0,07 ngày 13). Việc tăng HRT nhiều khả năng là *phản ứng* với sự sụt giảm đó |
| HRT S2 144 → 64 h (ngày 20) | — | **+0,34** (+0,19 đến +0,41) | Nguồn cấp 20 % rỉ đường bắt đầu từ ngày 15, nằm trong khoảng thời gian HRT 144 h |
| Rỉ đường 20 → 40 % (ngày 37) | −0,75 (−1,44 đến −0,09) | 0,00 | Nhỏ |
| Rỉ đường 40 → 60 % (ngày 51) | **+1,00** (+0,28 đến +1,46), +15 % | −0,12 trong ngắn hạn | MPR trở lại ≈ 0,92 trong cùng giai đoạn |
| Sự cố đường cấp liệu (ngày 66) | **−7,55** (−8,71 đến −6,69), −84 % | +0,05 | Sự cố thiết bị, không phải thay đổi thông số |
| pH S1 6 → 5,5 (ngày 69) | −3,66 (−6,92 đến −1,23) | +0,06 | 5 ngày trước đó đã bao gồm sự cố, nên **không tách được** tác động của pH khỏi sự cố |

**Ý nghĩa.**

- **Giai đoạn 1.** Trong lần chạy này, điều kiện sinh hydro tốt nhất quan sát được là 60 % rỉ đường ở pH ≈ 6,0. Sau sự cố, HPR không bao giờ hồi phục ở pH 5,5. Việc pH 5,5 tự nó có làm giảm H₂ hay không thì chưa được kiểm tra, vì thay đổi pH diễn ra 3 ngày sau sự cố.
- **Giai đoạn 2.** MPR cao nhất đúng vào lúc sản lượng hydro của giai đoạn 1 sụp đổ. Một cách giải thích hợp lý là phần đường không được chuyển hóa ở giai đoạn 1 đã đến giai đoạn 2 (outlet sugar giai đoạn 1 là 3,4–5,5 g/L) và được chuyển thành metan ở đó. Điều này gợi ý một **sự đánh đổi giữa hai giai đoạn**: điểm vận hành tối đa hóa H₂ có thể không tối đa hóa CH₄ hay tổng năng lượng. Muốn so sánh tổng năng lượng cần thể tích làm việc của hai bể, nhưng số liệu này không có trong tệp Excel.

## Giả thuyết cần kiểm tra trong lần chạy tiếp theo

Mỗi dòng là một điều dữ liệu hiện tại *gợi ý*, được diễn đạt thành một thí nghiệm có đối chứng. Mỗi giả thuyết, cùng với phương pháp phân tích của nó, cần được ghi lại **trước khi** lần chạy tiếp theo bắt đầu, để việc xác nhận không bị ảnh hưởng bởi kết quả.

| # | Giả thuyết | Thí nghiệm đề xuất | Bằng chứng hỗ trợ ở đây |
|---|---|---|---|
| H1 | Một phép đo tải hữu cơ online (COD hoặc đường) ở đầu ra giai đoạn 1 / đầu vào giai đoạn 2 mang thông tin mà các cảm biến hiện tại không có | Lắp đặt song song với phân tích phòng thí nghiệm hằng ngày; so sánh với giá trị phòng thí nghiệm, và kiểm tra xem nó có cải thiện dự báo MPR ngày hôm sau so với [mốc của mô hình kết hợp](COUPLED_TIMESERIES.md) không | Phần A: không soft sensor nào tốt hơn kết quả phòng thí nghiệm gần nhất. Liên hệ hằng ngày mạnh nhất giữa hai giai đoạn: S1 outlet COD ↔ S2 COD removal (r = +0,83) |
| H2 | Ở 60 % rỉ đường, pH giai đoạn 1 bằng 6,0 cho nhiều H₂ hơn pH 5,5 | Xen kẽ các khối pH 6,0 / 5,5, mỗi khối ≥ 7 ngày, không thay đổi thiết bị; lặp lại mỗi mức ít nhất hai lần | Phần C: 8,6 so với 1,5 L/L/d, nhưng lẫn với sự cố đường cấp liệu |
| H3 | ORP giai đoạn 1 càng âm thì sản lượng H₂ càng cao | Ghi ORP liên tục; kiểm tra xem ORP có đi trước thay đổi của HPR không (vài giờ đến 1 ngày) | Phần B: ρ trong giai đoạn = −0,41 |
| H4 | Nguồn cấp đậm đặc hơn (đường/COD đầu vào) làm tăng H₂ trong cùng một điều kiện vận hành | Thay đổi nồng độ nguồn cấp theo bậc có kế hoạch, giữ nguyên tỷ lệ rỉ đường và pH | Phần B: ρ trong giai đoạn = +0,39 (đường), +0,28 (COD) |
| H5 | Chuyển hóa H₂ thấp ở giai đoạn 1 làm tăng CH₄ ở giai đoạn 2 (cơ chất chuyển sang) | Chủ động thay đổi mức chuyển hóa ở giai đoạn 1 và đo cân bằng năng lượng của cả hai giai đoạn, có ghi thể tích bể | Phần C: MPR cao nhất (1,21) trong giai đoạn HPR thấp; outlet sugar giai đoạn 1 là 3,4–5,5 g/L |
| H6 | ORP giai đoạn 2 càng âm thì sản lượng CH₄ càng cao | Như H3, áp dụng cho giai đoạn 2 | Phần B: ρ trong giai đoạn = −0,24, tín hiệu yếu |

Với sáng chế, kết quả hữu ích sẽ là một **phương pháp hoặc hệ thống** kết hợp các điểm trên. Ví dụ: một phép đo tải hữu cơ online giữa hai giai đoạn, cộng với một quy tắc điều khiển (pH, nguồn cấp hoặc HRT), được chứng minh qua nhiều lần chạy lặp lại là cải thiện sản lượng hydro, metan hoặc tổng năng lượng so với vận hành thông thường. Dữ liệu hiện tại tạo cơ sở cho thiết kế đó, nhưng chưa chứng minh nó. Hãy trao đổi kế hoạch với luật sư sáng chế hoặc bộ phận chuyển giao công nghệ trước khi công bố hay trình bày các kết quả này.

## Hạn chế

- **Một lần chạy, một lần khởi động.** Mỗi thay đổi vận hành chỉ xảy ra một lần, theo một thứ tự cố định và cùng với sự trôi qua của thời gian. Giá trị trung bình theo giai đoạn và chênh lệch trước/sau không phải là tác động nhân quả.
- **Phân tích phòng thí nghiệm thưa.** COD và đường có 35 ngày quan sát, mỗi giai đoạn từ 1 đến 8 ngày. Khoảng tin cậy trong giai đoạn của chúng rộng.
- **Chỉ xét cùng ngày.** Phần B và C dùng giá trị cùng ngày. Ảnh hưởng có độ trễ từ giai đoạn 1 sang giai đoạn 2 được xét trong [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md).
- **Khoảng tin cậy bootstrap** coi các khối 3 ngày là độc lập và không tính đến việc chọn ngưỡng hay chọn giai đoạn. Chỉ nên xem chúng mang tính thăm dò.
- **Thông số vận hành chỉ thay đổi giữa các giai đoạn.** Tỷ lệ rỉ đường và HRT không đánh giá được trong từng giai đoạn, vì vậy chúng chỉ xuất hiện ở phần C.

## Danh sách tệp

| Tệp | Nội dung |
|---|---|
| `measurement_inventory.csv` | Mọi biến: đơn vị, loại (online / phòng thí nghiệm / thông số vận hành), số ngày có đo |
| `daily_measurements.csv` | Bảng theo ngày dùng cho cả ba phần, kèm giai đoạn vận hành |
| `soft_sensor_scores.csv` | MAE, R² và tỷ số so với mốc "dùng lại kết quả gần nhất" cho từng chỉ tiêu × cách kiểm tra × phương pháp × bộ đầu vào |
| `soft_sensor_predictions.csv` | Giá trị phòng thí nghiệm, giá trị phòng thí nghiệm gần nhất và mọi ước lượng soft sensor cho từng ngày có phân tích |
| `soft_sensor_drivers.csv` | Trọng số Ridge đã chuẩn hóa: ước lượng dựa vào những đầu vào online nào (mô tả) |
| `soft_sensor_performance.png`, `soft_sensor_<assay>.png` | Biểu đồ tổng hợp và một biểu đồ theo thời gian cho mỗi chỉ tiêu |
| `good_ranges.csv` | Theo mục tiêu × biến: dải giá trị của ngày sản lượng cao, trung vị, tương quan toàn lần chạy và trong giai đoạn kèm khoảng tin cậy, mức độ bằng chứng |
| `good_range_association_{HPR,MPR}.png`, `good_range_values_{HPR,MPR}.png` | Biểu đồ liên hệ và biểu đồ giá trị |
| `operating_periods.csv`, `operating_change_effects.csv` | Trung bình theo giai đoạn và chênh lệch trước/sau kèm khoảng tin cậy |
| `operating_periods_timeline.png`, `operating_change_effects.png` | Biểu đồ cho phần C |
| `provenance.json` | Mã băm tệp nguồn, nguồn của từng biến, các giai đoạn và kết quả kiểm tra ghi chú, thiết lập phương pháp |

Mã nguồn: [hydrogen_gra/sensor_design.py](hydrogen_gra/sensor_design.py). Kiểm thử: [tests/test_sensor_design.py](tests/test_sensor_design.py).
