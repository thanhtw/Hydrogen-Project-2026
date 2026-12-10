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
| Tín hiệu cảm biến | Một đại lượng đo được (biến) cùng với cảm biến vật lý cung cấp nó, ghi trong biểu đồ dạng `tín hiệu [cảm biến]` |
| lab now | Hiện chỉ đo ở phòng thí nghiệm; cảm biến tương ứng là thiết bị phân tích online được đề xuất |

## Mục đích và trả lời ngắn

Thí nghiệm tiếp theo sẽ thử nghiệm một cảm biến hoặc cách đo mới, cùng với các giá trị vận hành được chọn trước. Phân tích này dùng lần chạy hiện tại để quyết định **cần đo gì** và **nên thử những giá trị nào**. Nó trả lời bốn câu hỏi:

| Câu hỏi | Trả lời ngắn từ lần chạy hiện tại |
|---|---|
| **A.** Các cảm biến online hiện có có thay thế được các phép phân tích COD/đường chậm trong phòng thí nghiệm không? | **Không.** Với cả 6 chỉ tiêu, không có ước lượng soft sensor nào tốt hơn việc dùng lại kết quả phòng thí nghiệm gần nhất (cũ khoảng 2 ngày). Các cảm biến hiện tại không "nhìn thấy" tải hữu cơ đi ra khỏi giai đoạn 1, nên cần một điểm đo online riêng cho nó. |
| **B.** Giá trị nào của từng biến đi cùng sản lượng H₂ (HPR) hoặc CH₄ (MPR) cao? | Rất ít liên hệ còn đứng vững khi xét trong cùng một điều kiện vận hành. Rõ nhất là **ORP giai đoạn 1** (càng âm → càng nhiều H₂), **độ đậm đặc của nguồn cấp giai đoạn 1** (nhiều đường/COD đầu vào hơn → nhiều H₂ hơn) và, ở mức yếu, **ORP giai đoạn 2**. Nhiều "khoảng tốt" tính trên toàn bộ lần chạy, ví dụ COD removal và pH giai đoạn 2 cao, chỉ phản ánh xu hướng tăng dần của lần chạy. |
| **C.** Điều gì xảy ra khi người vận hành thay đổi một thông số? | HPR cao nhất ở **60 % rỉ đường với pH giai đoạn 1 ≈ 6** (8,6 L/L/d). HPR giảm 84 % khi **sự cố đường cấp liệu** xảy ra (ngày 66) và vẫn thấp sau khi **chuyển sang pH 5,5** (ngày 69), nhưng hai sự kiện này chồng lên nhau. MPR cao nhất trong giai đoạn cuối này (1,21 L/L/d). |
| **D.** Tín hiệu cảm biến nào quan trọng nhất (GRA + SHAP), và nên tích hợp cảm biến nào trước? | Với hydro, **các tín hiệu tải hữu cơ** từ thiết bị phân tích COD/đường ở nguồn cấp và giữa hai bể chiếm phần lớn mức độ quan trọng (S1 Sugar removal #1). Với metan, **đầu dò ORP S2** hiện có xếp hạng #1. **Ưu tiên tích hợp trước một thiết bị phân tích COD/đường online giữa hai bể**, kèm một thiết bị ở nguồn cấp để tính được hiệu suất loại bỏ. Thứ tự cho hydro không ổn định: GRA và SHAP không thống nhất, và khi chỉ dùng ngày đo thực tế thì ORP S1 đứng #1. |

Về vai trò của xếp hạng GRA và SHAP trong hồ sơ sáng chế, xem [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md).

**Phân tích này chứng minh được gì.** Đây là **giả thuyết cho các thí nghiệm có thiết kế, chưa phải giá trị vận hành đã được chứng minh**. Bằng chứng chỉ gồm một lần chạy bể phản ứng, 81 ngày và 35 ngày có phân tích phòng thí nghiệm (phần D nội suy giữa các ngày này). Mỗi thay đổi vận hành chỉ xảy ra một lần và lẫn với yếu tố thời gian. Một yêu cầu bảo hộ sáng chế cần các thí nghiệm có đối chứng được liệt kê trong mục [Giả thuyết cần kiểm tra](#giả-thuyết-cần-kiểm-tra-trong-lần-chạy-tiếp-theo).

## Cách chạy và kết quả đầu ra

```bash
python -m hydrogen_gra.pipeline                       # chạy cả ba bước (khoảng 95 giây)
python -m hydrogen_gra.pipeline --only sensor_design  # chỉ chạy bước này (khoảng 40 giây)
python -m hydrogen_gra.sensor_design --data Data/Data.xlsx
```

Kết quả được ghi vào [results/sensor_design/](results/sensor_design/): 18 tệp PNG, 13 tệp CSV, 1 tệp XLSX và `provenance.json`. Mọi bảng đều có cột `sensor`, và mọi biểu đồ ghi tín hiệu dưới dạng `tín hiệu [cảm biến]`, nên mỗi kết quả đều truy được về cảm biến vật lý cung cấp nó.

## Dữ liệu và các giai đoạn vận hành

Phần A–C chỉ dùng các giá trị đo thực tế: kết quả phân tích phòng thí nghiệm không được nội suy, nên mỗi chỉ tiêu có 35 ngày quan sát. Phần D điền các khoảng trống của phân tích bằng phương pháp nội suy tuyến tính của bài báo mẫu (xem [phần D](#d-tín-hiệu-cảm-biến-nào-quan-trọng-nhất-và-cảm-biến-nào-cần-tích-hợp-trước-gra--shap)). Ngày 58 của giai đoạn 1 có ghi chú lỗi (ống thoát khí chưa được nối), nên HPR và lưu lượng biogas của ngày đó được đặt là thiếu dữ liệu. [measurement_inventory.csv](results/sensor_design/measurement_inventory.csv) phân loại mọi biến thành:

- **đo online** (hằng ngày: pH, ORP, thành phần khí, lưu lượng biogas, sản lượng);
- **phân tích phòng thí nghiệm** (COD/đường, khoảng 2 ngày một lần);
- **thông số vận hành** (tỷ lệ rỉ đường, HRT giai đoạn 2).

### Bộ dữ liệu theo dõi và bản đồ cảm biến

Sau khi xử lý dữ liệu xong, bước này ghi ra một tệp chứa **mọi tín hiệu đầu vào và đầu ra theo từng ngày**, để theo dõi lần chạy mà không cần mở tệp Excel gốc:

| Tệp | Nội dung |
|---|---|
| [sensor_dataset.csv](results/sensor_design/sensor_dataset.csv) | Mỗi dòng là một ngày nuôi cấy: giai đoạn vận hành, ngày đó có phân tích phòng thí nghiệm hay không, cờ của ngày 58, rồi đến cả 26 tín hiệu. Các giá trị phân tích được điền bằng nội suy tuyến tính như ở phần D; sản lượng và cảm biến online không bao giờ được điền. Tiêu đề mỗi cột ghi đơn vị và cảm biến, ví dụ `S1 ORP (mV) [S1 ORP probe]` |
| [sensor_dataset.xlsx](results/sensor_design/sensor_dataset.xlsx) | Cùng dữ liệu cho Excel, gồm bốn sheet: `dataset` (như tệp CSV), `measured` (không nội suy), `value_source` (đo / nội suy / thiếu / thông số đặt cho từng ô) và `dictionary` |
| [sensor_dataset_dictionary.csv](results/sensor_design/sensor_dataset_dictionary.csv) | Mỗi dòng là một tín hiệu: đơn vị, cảm biến, vị trí, hiện trạng (cảm biến online / hiện đo ở PTN / thông số đặt), vai trò (đầu vào hay đầu ra của HPR và MPR), số ngày đo, nội suy và thiếu, sheet và cột nguồn |

Mỗi tín hiệu gắn với một cảm biến vật lý ([sensor_catalog.py](hydrogen_gra/sensor_catalog.py)):

| Cảm biến | Vị trí | Hiện trạng | Tín hiệu |
|---|---|---|---|
| Đầu dò pH S1 / đầu dò ORP S1 | bể giai đoạn 1 | online | S1 pH / S1 ORP |
| Thiết bị phân tích khí + lưu lượng kế S1 | đường khí giai đoạn 1 | online | Hàm lượng H₂, CO₂ S1, lưu lượng biogas S1, **HPR (đầu ra)** |
| Thiết bị phân tích COD/đường ở nguồn cấp | đầu vào giai đoạn 1 | hiện đo ở PTN | S1 Inlet sugar, S1 Inlet COD (+ hiệu suất loại bỏ S1) |
| Thiết bị phân tích COD/đường giữa hai bể | đầu ra giai đoạn 1 / đầu vào giai đoạn 2 | hiện đo ở PTN | S1 Outlet sugar, S1 Outlet COD (+ hiệu suất loại bỏ S1 và S2) |
| Đầu dò pH S2 / đầu dò ORP S2 | bể giai đoạn 2 | online | S2 pH / S2 ORP |
| Thiết bị phân tích khí + lưu lượng kế S2 | đường khí giai đoạn 2 | online | Hàm lượng CH₄, H₂, CO₂, N₂ S2, lưu lượng biogas S2, **MPR (đầu ra)** |
| Thiết bị phân tích COD/đường đầu ra S2 | đầu ra giai đoạn 2 | hiện đo ở PTN | S2 Outlet sugar, S2 Outlet COD (+ hiệu suất loại bỏ S2) |
| (thông số đặt, không có cảm biến) | công thức nguồn cấp / bơm cấp liệu S2 | thông số đặt | Tỷ lệ rỉ đường, HRT S2 |

Hiệu suất loại bỏ cần cả thiết bị phân tích phía trước và phía sau. Trong nhãn biểu đồ, thiết bị phân tích khí + lưu lượng kế được viết gọn là "gas sensor", và ", lab now" đánh dấu cảm biến chưa tồn tại (tín hiệu hiện vẫn là phân tích phòng thí nghiệm).

### Các giai đoạn vận hành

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

## D. Tín hiệu cảm biến nào quan trọng nhất, và cảm biến nào cần tích hợp trước? (GRA + SHAP)

**Giá trị thiếu: xử lý theo phương pháp của bài báo mẫu.** Các phép phân tích phòng thí nghiệm (COD/đường) chỉ được thực hiện vào 35 trong 81 ngày. Phần D điền các khoảng trống theo đúng cách của bài báo mẫu (Wang và cộng sự, *Int. J. Hydrogen Energy* 68 (2024) 388–397, mục 2.1): nội suy tuyến tính bằng hàm `interpolate()` của pandas, theo chiều mặc định (tiến), dọc theo lần chạy bể phản ứng duy nhất.
- **Được điền:** các ngày 2–80 nằm giữa hai ngày có phân tích.
- **Không bao giờ điền:** sản lượng (HPR, MPR) và các cảm biến online. Ngày 58 có ghi chú lỗi không có HPR, nên bị loại khỏi xếp hạng HPR.
- **Bị loại:** ngày 0–1, trước lần phân tích đầu tiên.

Còn lại **78 ngày cho HPR và 79 ngày cho MPR** (35 ngày đo thực tế cộng 43–44 ngày có giá trị phân tích được nội suy). Nội suy không tạo thêm số đo mới: các giá trị được điền chỉ là đường thẳng nối giữa các lần phân tích thật. Cùng phép xếp hạng nhưng chỉ trên 35 ngày đo thực tế được giữ trong cột `rank_measured_only`, để thấy kết quả phụ thuộc vào bước này đến mức nào.

**Phương pháp.** Với mỗi mục tiêu, mọi tín hiệu cảm biến ứng viên được xếp hạng bằng hai phương pháp trên các ngày đó.

- **GRA** (độ quan hệ xám; Deng, ξ = 0,5, chuẩn hóa min–max) đo mức độ hình dạng biến đổi theo ngày của một tín hiệu bám theo sản lượng. GRA kiểu Deng không phân biệt dấu, nên một tín hiệu giảm khi sản lượng tăng (ví dụ ORP) sẽ bị coi là "không giống". Vì vậy, mỗi tín hiệu như thế được **lấy đối xứng** (x → −x) trước khi tính độ quan hệ. Khi đó độ quan hệ đo sự giống nhau theo đúng chiều tín hiệu thực sự thay đổi. Độ quan hệ kiểu bài báo gốc (min–max + chia trung bình, không lấy đối xứng) được giữ trong cột `gra_rank_paper_style` để so sánh.
- **SHAP** là đóng góp tuyệt đối trung bình của mỗi tín hiệu vào ước lượng của một mô hình Random Forest nhỏ (300 cây, độ sâu 3), đơn vị L/L/d. Nó mô tả mô hình dựa vào tín hiệu nào. Để biết mô hình đó có ý nghĩa ngoài những ngày đã dùng để huấn luyện hay không, nó còn được chấm điểm trên từng **giai đoạn vận hành bị để riêng ra**.
- **Điểm tổng hợp**: điểm của mỗi phương pháp được chia cho giá trị lớn nhất của nó, rồi lấy trung bình hai điểm. **Tỷ lệ quan trọng %** = điểm tổng hợp / tổng, cùng định nghĩa như ở bước chuỗi thời gian kết hợp.
- **Độ ổn định**: 200 lần lấy mẫu lại bootstrap theo khối (khối 3 ngày, trong cùng giai đoạn) ghi lại tần suất mỗi tín hiệu lọt vào top 3 của từng phương pháp (`gra_top3_share`, `shap_top3_share`).

Không đưa vào xếp hạng:
- Các thông số vận hành (rỉ đường, HRT); chúng được xét ở phần C.
- Hàm lượng H₂ và CH₄, vì sản lượng = lưu lượng khí × hàm lượng.
- Hàm lượng CO₂ giai đoạn 1: H₂ + CO₂ ≈ 88 % khí giai đoạn 1, nên nó là hình ảnh phản chiếu của hàm lượng H₂ và sẽ đứng đầu vì lý do hiển nhiên.

Thiết bị phân tích khí và lưu lượng kế vẫn luôn cần thiết, vì chúng định nghĩa sản lượng.

### Sản lượng hydro (giai đoạn 1)

| Hạng | Tín hiệu | Cảm biến | Tỷ lệ quan trọng | Hạng GRA | Hạng SHAP | Hạng khi chỉ dùng ngày đo thực tế | Đứng vững trong giai đoạn (phần B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **S1 Sugar removal** | thiết bị phân tích COD/đường ở nguồn cấp + giữa hai bể (hiện đo ở PTN) | 19,9 % | 7 | 1 | 3 | ✓ (ngược xu hướng) |
| 2 | S1 Outlet sugar | thiết bị phân tích COD/đường giữa hai bể (hiện đo ở PTN) | 13,7 % | 8 | 2 | 5 | ✓ (ngược xu hướng) |
| 3 | **S1 Inlet sugar** | thiết bị phân tích COD/đường ở nguồn cấp (hiện đo ở PTN) | 12,1 % | 3 | 4 | 6 | ✓ |
| 4 | **S1 ORP** | đầu dò ORP S1 (online) | 11,7 % | 5 | 3 | 1 | ✓ (ρ = −0,41) |
| 5 | S1 COD removal | thiết bị phân tích ở nguồn cấp + giữa hai bể (hiện đo ở PTN) | 11,6 % | 2 | 5 | 4 | ✓ |
| 6 | S1 pH | đầu dò pH S1 (online) | 11,5 % | 1 | 7 | 2 | — (yếu) |
| 7 | S1 Inlet COD | thiết bị phân tích COD/đường ở nguồn cấp (hiện đo ở PTN) | 10,3 % | 4 | 8 | 8 | ✓ |
| 8 | S1 Outlet COD | thiết bị phân tích COD/đường giữa hai bể (hiện đo ở PTN) | 9,3 % | 6 | 6 | 7 | — |

(PTN = phòng thí nghiệm.)

![Mức độ quan trọng của tín hiệu cảm biến với HPR](results/sensor_design/feature_importance_HPR.png)

**Cách đọc biểu đồ mức độ quan trọng.** Nhãn mỗi hàng gồm hạng, tín hiệu và, trong ngoặc vuông, cảm biến cung cấp tín hiệu đó. "lab now" nghĩa là hiện tín hiệu chỉ được đo ở phòng thí nghiệm, nên cảm biến tương ứng là một thiết bị phân tích mới được đề xuất. Dấu ✓ đánh dấu tín hiệu có liên hệ đứng vững trong từng giai đoạn vận hành (phần B). Ba ô lần lượt là độ quan hệ GRA, |SHAP| trung bình và tỷ lệ quan trọng tổng hợp. Số trong ngoặc sau mỗi thanh là hạng riêng của phương pháp đó.

**Độ tin cậy.** Thứ hạng này **yếu**:
- GRA và SHAP không thống nhất (tương quan thứ hạng −0,64). GRA đặt S1 pH, S1 COD removal và S1 Inlet sugar lên đầu. SHAP đặt các tín hiệu đường lên đầu, và hai vị trí đầu của điểm tổng hợp chủ yếu đến từ SHAP.
- Mô hình rừng khớp tốt với 78 ngày (R² 0,86) nhưng thất bại trên giai đoạn vận hành chưa thấy (R² −0,17). Do đó, giá trị SHAP chỉ mô tả những ngày này, không phải một quy luật áp dụng được cho điều kiện khác.
- Thứ tự phụ thuộc vào bước nội suy: nó chỉ thống nhất ở mức vừa phải với xếp hạng trên ngày đo thực tế (ρ = +0,40). Khi chỉ dùng ngày đo thực tế, **S1 ORP đứng #1** và S1 pH #2. Chuỗi đường sau nội suy là các đường thẳng trơn bám theo xu hướng của lần chạy, mà mô hình rừng rất dễ khớp. Vì vậy, việc các tín hiệu đường vươn lên một phần là hệ quả của nội suy.
- Tỷ lệ bootstrap cho thấy phần ổn định của bức tranh:
  - S1 Sugar removal lọt vào top 3 của SHAP trong 92 % số lần lấy mẫu lại (GRA: 2 %).
  - S1 COD removal lọt vào top 3 của GRA trong 100 % số lần, và S1 pH trong 91 %.
  - S1 Inlet sugar là tín hiệu duy nhất thường xuyên lọt vào cả hai top 3 (GRA 62 %, SHAP 53 %).
  - S1 ORP lọt vào top 3 trong 30 % (GRA) và 42 % (SHAP) số lần.

Vì vậy, kết luận vững cho giai đoạn 1 là **"các tín hiệu tải hữu cơ (COD/đường ở nguồn cấp và giữa hai bể) mang phần lớn thông tin"**, chứ không phải một thứ tự chính xác. GRA kiểu bài báo gốc một lần nữa đặt pH lên đầu, cho thấy cách tiền xử lý GRA ảnh hưởng lớn thế nào ([README §4](README.md#4-gra-shap-and-variable-scatter-plots)).

### Sản lượng metan (giai đoạn 2)

| Hạng | Tín hiệu | Cảm biến | Tỷ lệ quan trọng | Hạng GRA | Hạng SHAP | Hạng khi chỉ dùng ngày đo thực tế | Đứng vững trong giai đoạn (phần B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **S2 ORP** | đầu dò ORP S2 (online) | 18,2 % | 6 | 1 | 1 | ✓ (yếu, ρ = −0,24) |
| 2 | S2 Outlet COD | thiết bị phân tích COD/đường đầu ra S2 (hiện đo ở PTN) | 12,8 % | 1 | 2 | 2 | — (chỉ là xu hướng) |
| 3 | S2 COD removal | thiết bị giữa hai bể + đầu ra S2 (hiện đo ở PTN) | 10,9 % | 2 | 4 | 3 | — (chỉ là xu hướng) |
| 4 | HPR (cùng ngày) | thiết bị phân tích khí + lưu lượng kế S1 (online) | 9,6 % | 3 | 5 | 4 | ✓ (ngược xu hướng) |
| 5 | S1 pH | đầu dò pH S1 (online) | 8,9 % | 4 | 7 | 8 | — |
| 6 | S2 pH | đầu dò pH S2 (online) | 8,6 % | 5 | 9 | 5 | — (chỉ là xu hướng) |
| 7 | S1 Outlet sugar | thiết bị phân tích COD/đường giữa hai bể (hiện đo ở PTN) | 8,3 % | 8 | 3 | 7 | — |
| 8 | S2 Sugar removal | thiết bị giữa hai bể + đầu ra S2 (hiện đo ở PTN) | 8,2 % | 7 | 10 | 6 | ✓ (yếu) |
| 9 | S2 CO₂ content | thiết bị phân tích khí + lưu lượng kế S2 (online) | 7,3 % | 10 | 6 | 10 | ✓ |
| 10 | S1 Outlet COD | thiết bị phân tích COD/đường giữa hai bể (hiện đo ở PTN) | 7,2 % | 9 | 8 | 9 | — |

![Mức độ quan trọng của tín hiệu cảm biến với MPR](results/sensor_design/feature_importance_MPR.png)

**Độ tin cậy.** Thứ hạng này ở mức **trung bình** và hầu như không bị ảnh hưởng bởi nội suy:
- Bốn vị trí đầu giống hệt xếp hạng khi chỉ dùng ngày đo thực tế (ρ = +0,90).
- GRA và SHAP thống nhất một phần (ρ = +0,33).
- Mô hình rừng vẫn giữ được một phần khả năng dự đoán trên giai đoạn chưa thấy (R² 0,61).
- S2 Outlet COD lọt vào top 3 của cả hai phương pháp trong 94–100 % số lần lấy mẫu lại, và S2 COD removal trong 100 % (GRA). Tuy nhiên, phần B cho thấy liên hệ của chúng với MPR là do xu hướng của lần chạy và biến mất khi xét trong từng giai đoạn. Chúng **quan trọng để mô tả lần chạy này, nhưng chưa phải biến điều khiển đã được chứng minh**.
- S2 ORP lọt vào top 3 của SHAP trong mọi lần lấy mẫu lại, nhưng chỉ lọt vào top 3 của GRA trong 5 % số lần.

**Cách đọc biểu đồ SHAP** (`shap_beeswarm_HPR.png`, `shap_beeswarm_MPR.png`). Nhãn hàng ghi tín hiệu và, trong ngoặc vuông, cảm biến của nó. Mỗi chấm là một ngày (giá trị phân tích được nội suy như trên). Vị trí ngang cho biết tín hiệu đó làm ước lượng của mô hình tăng (sang phải) hay giảm (sang trái) bao nhiêu L/L/d; màu là giá trị của tín hiệu (đỏ cao, xanh thấp). Trong biểu đồ MPR, S2 ORP màu đỏ (ít âm hơn) nằm xa về bên trái: những ngày ORP ít âm hơn có ước lượng metan thấp hơn. Điều này khớp với chiều tìm được ở phần B.

![SHAP với MPR](results/sensor_design/shap_beeswarm_MPR.png)

### Thứ tự ưu tiên cảm biến

Các tín hiệu được gộp theo cảm biến vật lý có thể cung cấp chúng online ([sensor_priority.csv](results/sensor_design/sensor_priority.csv)). Hiệu suất loại bỏ cần cả thiết bị phân tích phía trước và phía sau, nên được tính cho cả hai. Quy tắc ưu tiên dùng đồng thời ba yếu tố:

1. **Mức độ quan trọng**: có tín hiệu nào của cảm biến nằm trong top 3 của HPR hoặc MPR không?
2. **Bằng chứng**: liên hệ của chính tín hiệu đó có đứng vững trong từng giai đoạn vận hành (phần B) không, hay chỉ đi theo xu hướng của lần chạy?
3. **Hiện trạng**: tín hiệu đó đã được đo online chưa, hay chỉ đo trong phòng thí nghiệm?

| Ưu tiên | Cảm biến (vị trí) | Hiện tại | Lý do |
|---|---|---|---|
| **1. Tích hợp trước** | **Thiết bị phân tích COD/đường giữa hai bể** (đầu ra giai đoạn 1 / đầu vào giai đoạn 2) | chỉ phòng thí nghiệm | S1 Sugar removal (HPR #1) và S1 Outlet sugar (HPR #2) đứng vững trong giai đoạn; các tín hiệu của nó chiếm 54 % tỷ lệ quan trọng của HPR và 35 % của MPR; phần A cho thấy chúng **không ước lượng được** từ các cảm biến hiện có; liên hệ giữa hai giai đoạn mạnh nhất (r = +0,83) |
| **1. Tích hợp trước** | **Thiết bị phân tích COD/đường ở nguồn cấp** (đầu vào giai đoạn 1) | chỉ phòng thí nghiệm | S1 Inlet sugar xếp hạng #3 với HPR và đứng vững trong giai đoạn; cần đi cùng thiết bị giữa hai bể để tính hiệu suất loại bỏ; các tín hiệu của nó chiếm 54 % tỷ lệ quan trọng của HPR |
| 2. Đã có online: dùng làm chỉ báo | Đầu dò ORP S2 | online | #1 với MPR cả khi có nội suy lẫn khi chỉ dùng ngày đo thực tế, đứng vững trong giai đoạn (yếu). Cần ghi liên tục, không chỉ một lần mỗi ngày |
| 3. Quan trọng nhưng do xu hướng | Thiết bị phân tích COD/đường đầu ra giai đoạn 2 | chỉ phòng thí nghiệm | Hạng #2/#3 với MPR, nhưng chỉ là xu hướng; cần kiểm chứng ở lần chạy tiếp theo trước khi dựa vào |
| 4. Ưu tiên thấp (theo quy tắc) | Đầu dò ORP S1 | online | Hạng #4 với HPR ở đây, nhưng **#1 khi chỉ dùng ngày đo thực tế** và đứng vững trong giai đoạn (ρ = −0,41). Đầu dò đã có sẵn, nên vẫn ghi liên tục; H3 vẫn kiểm tra nó |
| 4. Ưu tiên thấp | Đầu dò pH S1 | online | Hạng #6 với HPR; #1 theo GRA nhưng không có tín hiệu trong giai đoạn. pH nên được xem là giá trị đặt cần thử nghiệm (phần C, H2) |
| 4. Ưu tiên thấp | Thiết bị phân tích khí + lưu lượng kế S1 và S2, đầu dò pH S2 | online | Vẫn cần để đo sản lượng; ngoài ra ít bổ sung thông tin giải thích |

![Thứ tự ưu tiên cảm biến](results/sensor_design/sensor_priority.png)

**Ý nghĩa.** Ba góc nhìn độc lập cùng chỉ về một điểm đo:
- mức độ quan trọng theo GRA và SHAP (phần D);
- liên hệ trong từng giai đoạn (phần B);
- việc các soft sensor thất bại (phần A).

Điểm đo đó là **tải hữu cơ đi ra khỏi giai đoạn 1 và đi vào giai đoạn 2**. Nếu chỉ tích hợp được một cảm biến mới, đó nên là thiết bị phân tích COD (hoặc đường/tải hữu cơ) online **giữa hai bể**. Thêm một thiết bị thứ hai ở nguồn cấp thì tính được hiệu suất loại bỏ online. Cả hai đầu dò ORP hiện có nên được ghi với tần suất cao: ORP S2 là tín hiệu hàng đầu cho metan, còn ORP S1 là tín hiệu online hàng đầu cho hydro khi chỉ xét ngày đo thực tế.

Các thứ hạng này đến từ một lần chạy với 35 ngày phân tích thật; các ngày phân tích còn lại là giá trị nội suy. Chúng xác định thứ tự ưu tiên cho thí nghiệm tiếp theo (H1, H3, H6); chúng không chứng minh rằng cảm biến sẽ làm tăng sản lượng.

## Giả thuyết cần kiểm tra trong lần chạy tiếp theo

Mỗi dòng là một điều dữ liệu hiện tại *gợi ý*, được diễn đạt thành một thí nghiệm có đối chứng. Mỗi giả thuyết, cùng với phương pháp phân tích của nó, cần được ghi lại **trước khi** lần chạy tiếp theo bắt đầu, để việc xác nhận không bị ảnh hưởng bởi kết quả.

| # | Giả thuyết | Thí nghiệm đề xuất | Bằng chứng hỗ trợ ở đây |
|---|---|---|---|
| H1 | Một phép đo tải hữu cơ online (COD hoặc đường) ở đầu ra giai đoạn 1 / đầu vào giai đoạn 2 mang thông tin mà các cảm biến hiện tại không có | Lắp đặt song song với phân tích phòng thí nghiệm hằng ngày; so sánh với giá trị phòng thí nghiệm, và kiểm tra xem nó có cải thiện dự báo MPR ngày hôm sau so với [mốc của mô hình kết hợp](COUPLED_TIMESERIES.md) không | Phần A: không soft sensor nào tốt hơn kết quả phòng thí nghiệm gần nhất. Phần D: cảm biến được ưu tiên số 1 theo GRA/SHAP (S1 Sugar removal hạng #1 với HPR). Liên hệ hằng ngày mạnh nhất giữa hai giai đoạn: S1 outlet COD ↔ S2 COD removal (r = +0,83) |
| H2 | Ở 60 % rỉ đường, pH giai đoạn 1 bằng 6,0 cho nhiều H₂ hơn pH 5,5 | Xen kẽ các khối pH 6,0 / 5,5, mỗi khối ≥ 7 ngày, không thay đổi thiết bị; lặp lại mỗi mức ít nhất hai lần | Phần C: 8,6 so với 1,5 L/L/d, nhưng lẫn với sự cố đường cấp liệu |
| H3 | ORP giai đoạn 1 càng âm thì sản lượng H₂ càng cao | Ghi ORP liên tục; kiểm tra xem ORP có đi trước thay đổi của HPR không (vài giờ đến 1 ngày) | Phần B: ρ trong giai đoạn = −0,41. Phần D: hạng #1 với HPR khi chỉ dùng ngày đo thực tế, #4 khi có nội suy |
| H4 | Nguồn cấp đậm đặc hơn (đường/COD đầu vào) làm tăng H₂ trong cùng một điều kiện vận hành | Thay đổi nồng độ nguồn cấp theo bậc có kế hoạch, giữ nguyên tỷ lệ rỉ đường và pH | Phần B: ρ trong giai đoạn = +0,39 (đường), +0,28 (COD) |
| H5 | Chuyển hóa H₂ thấp ở giai đoạn 1 làm tăng CH₄ ở giai đoạn 2 (cơ chất chuyển sang) | Chủ động thay đổi mức chuyển hóa ở giai đoạn 1 và đo cân bằng năng lượng của cả hai giai đoạn, có ghi thể tích bể | Phần C: MPR cao nhất (1,21) trong giai đoạn HPR thấp; outlet sugar giai đoạn 1 là 3,4–5,5 g/L |
| H6 | ORP giai đoạn 2 càng âm thì sản lượng CH₄ càng cao | Như H3, áp dụng cho giai đoạn 2 | Phần B: ρ trong giai đoạn = −0,24, tín hiệu yếu. Phần D: hạng #1 với MPR (SHAP) |

Với sáng chế, kết quả hữu ích sẽ là một **phương pháp hoặc hệ thống** kết hợp các điểm trên. Ví dụ: một phép đo tải hữu cơ online giữa hai giai đoạn, cộng với một quy tắc điều khiển (pH, nguồn cấp hoặc HRT), được chứng minh qua nhiều lần chạy lặp lại là cải thiện sản lượng hydro, metan hoặc tổng năng lượng so với vận hành thông thường. Dữ liệu hiện tại tạo cơ sở cho thiết kế đó, nhưng chưa chứng minh nó. Hãy trao đổi kế hoạch với luật sư sáng chế hoặc bộ phận chuyển giao công nghệ trước khi công bố hay trình bày các kết quả này.

## Hạn chế

- **Một lần chạy, một lần khởi động.** Mỗi thay đổi vận hành chỉ xảy ra một lần, theo một thứ tự cố định và cùng với sự trôi qua của thời gian. Giá trị trung bình theo giai đoạn và chênh lệch trước/sau không phải là tác động nhân quả.
- **Phân tích phòng thí nghiệm thưa.** COD và đường có 35 ngày quan sát, mỗi giai đoạn từ 1 đến 8 ngày. Khoảng tin cậy trong giai đoạn của chúng rộng.
- **Giá trị phân tích được nội suy ở phần D.** Theo bài báo mẫu, phần D điền 43–44 ngày phân tích bằng đường thẳng nối giữa các lần đo. Các giá trị này không phải số đo. Chúng làm trơn chuỗi và có thể khiến SHAP ưu ái các tín hiệu phân tích (so sánh với `rank_measured_only`). Điểm kiểm tra bỏ-một-giai-đoạn của mô hình rừng cũng hơi lạc quan, vì các giá trị được điền gần ranh giới giai đoạn vay thông tin từ giai đoạn bên cạnh.
- **Chỉ xét cùng ngày.** Phần B, C và D dùng giá trị cùng ngày. Ảnh hưởng có độ trễ từ giai đoạn 1 sang giai đoạn 2 được xét trong [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md).
- **Khoảng tin cậy bootstrap** coi các khối 3 ngày là độc lập và không tính đến việc chọn ngưỡng hay chọn giai đoạn. Chỉ nên xem chúng mang tính thăm dò.
- **GRA và SHAP chỉ mang tính mô tả.** Cả hai chạy trên 78–79 ngày, trong đó 35 ngày có phân tích thật, và mô hình rừng cho HPR không áp dụng được cho giai đoạn chưa thấy. Thứ hạng là mức độ quan trọng *trong lần chạy này*, không phải tác động nhân quả.
- **Thông số vận hành chỉ thay đổi giữa các giai đoạn.** Tỷ lệ rỉ đường và HRT không đánh giá được trong từng giai đoạn, vì vậy chúng chỉ xuất hiện ở phần C.

## Danh sách tệp

| Tệp | Nội dung |
|---|---|
| `sensor_dataset.csv`, `sensor_dataset.xlsx`, `sensor_dataset_dictionary.csv` | Bộ dữ liệu theo dõi: mọi tín hiệu đầu vào và đầu ra theo ngày kèm cảm biến, cờ đo/nội suy, và từ điển tín hiệu (xem [Bộ dữ liệu theo dõi](#bộ-dữ-liệu-theo-dõi-và-bản-đồ-cảm-biến)) |
| `measurement_inventory.csv` | Mọi biến: cảm biến, vị trí cảm biến, đơn vị, loại (online / phòng thí nghiệm / thông số vận hành), số ngày có đo |
| `daily_measurements.csv` | Bảng số đo theo ngày (không nội suy), kèm giai đoạn vận hành |
| `soft_sensor_scores.csv` | MAE, R² và tỷ số so với mốc "dùng lại kết quả gần nhất" cho từng chỉ tiêu × cách kiểm tra × phương pháp × bộ đầu vào, kèm cảm biến mà chỉ tiêu đó đại diện (`sensor_to_replace`) |
| `soft_sensor_predictions.csv` | Giá trị phòng thí nghiệm, giá trị phòng thí nghiệm gần nhất và mọi ước lượng soft sensor cho từng ngày có phân tích |
| `soft_sensor_drivers.csv` | Trọng số Ridge đã chuẩn hóa: ước lượng dựa vào những đầu vào online nào và cảm biến của chúng (`input_sensor`) (mô tả) |
| `soft_sensor_performance.png`, `soft_sensor_<assay>.png` | Biểu đồ tổng hợp và một biểu đồ theo thời gian cho mỗi chỉ tiêu |
| `good_ranges.csv` | Theo mục tiêu × biến, kèm cảm biến và hiện trạng: dải giá trị của ngày sản lượng cao, trung vị, tương quan toàn lần chạy và trong giai đoạn kèm khoảng tin cậy, mức độ bằng chứng |
| `good_range_association_{HPR,MPR}.png`, `good_range_values_{HPR,MPR}.png` | Biểu đồ liên hệ và biểu đồ giá trị |
| `operating_periods.csv`, `operating_change_effects.csv` | Trung bình theo giai đoạn và chênh lệch trước/sau kèm khoảng tin cậy |
| `operating_periods_timeline.png`, `operating_change_effects.png` | Biểu đồ cho phần C |
| `feature_importance.csv` | Theo mục tiêu × tín hiệu: cảm biến, vị trí và hiện trạng, độ quan hệ GRA đã căn chiều và hạng, hạng GRA kiểu bài báo gốc, \|SHAP\| trung bình, điểm tổng hợp, tỷ lệ quan trọng %, tỷ lệ lọt top 3 khi bootstrap, hạng khi chỉ dùng ngày đo thực tế |
| `feature_importance_shap_values.csv` | Giá trị SHAP cho từng ngày và từng tín hiệu, kèm giá trị gốc và cờ `interpolated` cho các ngày có giá trị phân tích được điền |
| `sensor_priority.csv` | Theo cảm biến vật lý: vị trí, hiện trạng online/phòng thí nghiệm, các biến, hạng tốt nhất, tổng tỷ lệ quan trọng, nhóm ưu tiên và lý do |
| `feature_importance_{HPR,MPR}.png`, `shap_beeswarm_{HPR,MPR}.png`, `sensor_priority.png` | Biểu đồ cho phần D |
| `provenance.json` | Mã băm tệp nguồn, nguồn của từng biến, bản đồ cảm biến, các giai đoạn và kết quả kiểm tra ghi chú, thiết lập nội suy và phương pháp |

Mã nguồn: [hydrogen_gra/sensor_design.py](hydrogen_gra/sensor_design.py), [sensor_importance.py](hydrogen_gra/sensor_importance.py) (phần D) và [sensor_catalog.py](hydrogen_gra/sensor_catalog.py) (bản đồ cảm biến). Kiểm thử: [tests/test_sensor_design.py](tests/test_sensor_design.py).
