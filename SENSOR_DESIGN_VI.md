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
| VSS | Chất rắn lơ lửng bay hơi, đại diện cho sinh khối vi sinh |
| Antifoam | Chất chống tạo bọt (dầu silicon) |
| COD removal / Sugar removal | Phần trăm COD / đường tổng được loại bỏ (không phải nồng độ) |
| Soft sensor | "Cảm biến mềm": mô hình ước lượng một chỉ tiêu khó đo từ các tín hiệu đo online dễ có |
| Tín hiệu cảm biến | Một đại lượng đo được (biến) cùng với cảm biến vật lý cung cấp nó, ghi trong biểu đồ dạng `tín hiệu [cảm biến]` |
| lab now | Hiện chỉ đo ở phòng thí nghiệm; cảm biến tương ứng là thiết bị phân tích online được đề xuất |
| Quy mô phòng thí nghiệm / pilot | Lab scale (bể 2 L + 2 L) / pilot scale (bể 60 L + 550 L) |

## Mục đích và trả lời ngắn

Thí nghiệm tiếp theo sẽ thử nghiệm một cảm biến hoặc cách đo mới, cùng với các giá trị vận hành được chọn trước. Phân tích này dùng các lần chạy đã có để quyết định **cần đo gì** và **nên thử những giá trị nào**. Tệp `Data/Data-v2.xlsx` hiện chứa hai lần chạy hai giai đoạn, được phân tích riêng bằng cùng một phương pháp:

- **Quy mô phòng thí nghiệm** (bể 2 L + 2 L, 81 ngày, 35 ngày có phân tích phòng thí nghiệm): phần A–D bên dưới.
- **Quy mô pilot** (bể 60 L + 550 L, 29 ngày của lần chạy chính thức, 15 ngày có phân tích): [Quy mô pilot](#quy-mô-pilot-phần-ad).

Phần thứ ba so sánh hai quy mô: [Quy mô phòng thí nghiệm và quy mô pilot](#quy-mô-phòng-thí-nghiệm-và-quy-mô-pilot).

| Câu hỏi | Quy mô phòng thí nghiệm | Quy mô pilot |
|---|---|---|
| **A.** Cảm biến online hiện có có thay thế được phân tích COD/đường chậm trong phòng thí nghiệm không? | **Không.** Không soft sensor nào tốt hơn việc dùng lại kết quả phòng thí nghiệm gần nhất, với cả 6 chỉ tiêu | **Không, với COD.** Với đường đầu ra giai đoạn 1, mô hình rừng tốt hơn kết quả gần nhất (tỷ số sai số 0,57–0,64), nhưng chỉ trên 4–9 ngày kiểm tra |
| **B.** Giá trị nào đi cùng HPR hoặc MPR cao trong cùng một điều kiện vận hành? | **ORP giai đoạn 1** càng âm, **nguồn cấp** càng đậm đặc, và ở mức yếu **ORP giai đoạn 2** càng âm | **pH giai đoạn 1** cao hơn, **sinh khối (VSS) giai đoạn 1** nhiều hơn, **pH giai đoạn 2** cao hơn, **COD đầu ra giai đoạn 1** cao hơn (với MPR) |
| **C.** Các thay đổi vận hành đã tác động thế nào? | HPR cao nhất ở 60 % rỉ đường, pH ≈ 6 (8,6 L/L/d); sự cố đường cấp liệu làm giảm 84 % | Bịt kín nắp bể làm HPR đo được tăng 67 %. Sau đó HPR giảm từ ngày 14; chất chống bọt được giảm vào ngày 22 *vì* sự sụt giảm đó |
| **D.** Tín hiệu cảm biến nào quan trọng nhất (GRA + SHAP), cảm biến nào cần trước? | Các tín hiệu tải hữu cơ với HPR; đầu dò ORP S2 với MPR | S1 COD removal, pH S1, VSS S1 với HPR; pH S2, COD đầu ra S1, VSS S2 với MPR |
| **Cảm biến cần tích hợp trước** | **Thiết bị phân tích COD/đường giữa hai bể** (+ thiết bị ở nguồn cấp) | **Thiết bị phân tích COD/đường giữa hai bể** (+ cảm biến sinh khối/VSS giai đoạn 1) |

**Kết luận duy nhất đứng vững ở cả hai quy mô:** tích hợp một thiết bị phân tích COD/đường (tải hữu cơ) online **giữa hai bể**. Các thứ hạng chi tiết không lặp lại từ phòng thí nghiệm sang pilot: những tín hiệu có ở cả hai nơi xếp theo thứ tự gần như không liên quan (ρ = −0,64 với HPR, −0,07 với MPR). Hãy xem mọi thứ hạng là đặc thù của lần chạy đó.

Về vai trò của xếp hạng GRA và SHAP trong hồ sơ sáng chế, xem [PATENT_GRA_SHAP_VI.md](PATENT_GRA_SHAP_VI.md).

**Phân tích này chứng minh được gì.** Đây là **giả thuyết cho các thí nghiệm có thiết kế, chưa phải giá trị vận hành đã được chứng minh**. Mỗi quy mô chỉ có một lần chạy. Mỗi thay đổi vận hành chỉ xảy ra một lần và lẫn với yếu tố thời gian, và hai lần chạy dùng nguồn cấp và thời gian khác nhau. Một yêu cầu bảo hộ sáng chế cần các thí nghiệm có đối chứng được liệt kê trong mục [Giả thuyết cần kiểm tra](#giả-thuyết-cần-kiểm-tra-trong-lần-chạy-tiếp-theo).

## Cách chạy và kết quả đầu ra

```bash
python -m hydrogen_gra.pipeline                       # chạy cả ba bước (khoảng 2,5 phút)
python -m hydrogen_gra.sensor_design                  # chỉ chạy bước này (khoảng 70 giây)
python -m hydrogen_gra.sensor_design --data Data/Data-v2.xlsx
```

Kết quả được ghi vào [results/sensor_design/](results/sensor_design/), mỗi quy mô một thư mục, cộng thêm thư mục so sánh:

| Thư mục | Nội dung |
|---|---|
| [lab_scale/](results/sensor_design/lab_scale/) | Phần 0 và A–D cho lần chạy phòng thí nghiệm: 18 PNG, 13 CSV, 1 XLSX, `provenance.json` |
| [pilot_scale/](results/sensor_design/pilot_scale/) | Cùng các tệp đó cho lần chạy pilot |
| [scale_comparison/](results/sensor_design/scale_comparison/) | So sánh phòng thí nghiệm và pilot: 3 PNG, 7 CSV |

Mọi bảng đều có cột `sensor`, và mọi biểu đồ ghi tín hiệu dưới dạng `tín hiệu [cảm biến]`, nên mỗi kết quả đều truy được về cảm biến vật lý cung cấp nó. Tiêu đề biểu đồ bắt đầu bằng tên quy mô.

## Dữ liệu và các giai đoạn vận hành

Hai quy mô được chuẩn bị theo cùng một cách. Phần này mô tả quy mô phòng thí nghiệm; chi tiết của pilot nằm ở [Quy mô pilot](#quy-mô-pilot-phần-ad). Phần A–C chỉ dùng các giá trị đo thực tế: kết quả phân tích phòng thí nghiệm không được nội suy, nên mỗi chỉ tiêu có 35 ngày quan sát. Phần D điền các khoảng trống của phân tích bằng phương pháp nội suy tuyến tính của bài báo mẫu (xem [phần D](#d-tín-hiệu-cảm-biến-nào-quan-trọng-nhất-và-cảm-biến-nào-cần-tích-hợp-trước-gra--shap)). Ngày 58 của giai đoạn 1 có ghi chú lỗi (ống thoát khí chưa được nối), nên HPR và lưu lượng biogas của ngày đó được đặt là thiếu dữ liệu. [measurement_inventory.csv](results/sensor_design/lab_scale/measurement_inventory.csv) phân loại mọi biến thành:

- **đo online** (hằng ngày: pH, ORP, thành phần khí, lưu lượng biogas, sản lượng);
- **phân tích phòng thí nghiệm** (COD/đường, khoảng 2 ngày một lần);
- **thông số vận hành** (tỷ lệ rỉ đường, HRT giai đoạn 2).

### Bộ dữ liệu theo dõi và bản đồ cảm biến

Sau khi xử lý dữ liệu xong, bước này ghi ra một tệp chứa **mọi tín hiệu đầu vào và đầu ra theo từng ngày**, để theo dõi lần chạy mà không cần mở tệp Excel gốc:

| Tệp | Nội dung |
|---|---|
| [sensor_dataset.csv](results/sensor_design/lab_scale/sensor_dataset.csv) | Mỗi dòng là một ngày nuôi cấy: giai đoạn vận hành, ngày đó có phân tích phòng thí nghiệm hay không, cờ của ngày 58, rồi đến cả 26 tín hiệu. Các giá trị phân tích được điền bằng nội suy tuyến tính như ở phần D; sản lượng và cảm biến online không bao giờ được điền. Tiêu đề mỗi cột ghi đơn vị và cảm biến, ví dụ `S1 ORP (mV) [S1 ORP probe]` |
| [sensor_dataset.xlsx](results/sensor_design/lab_scale/sensor_dataset.xlsx) | Cùng dữ liệu cho Excel, gồm bốn sheet: `dataset` (như tệp CSV), `measured` (không nội suy), `value_source` (đo / nội suy / thiếu / thông số đặt cho từng ô) và `dictionary` |
| [sensor_dataset_dictionary.csv](results/sensor_design/lab_scale/sensor_dataset_dictionary.csv) | Mỗi dòng là một tín hiệu: đơn vị, cảm biến, vị trí, hiện trạng (cảm biến online / hiện đo ở PTN / thông số đặt), vai trò (đầu vào hay đầu ra của HPR và MPR), số ngày đo, nội suy và thiếu, sheet và cột nguồn |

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
| Đầu dò nhiệt độ S1 / S2 | bể giai đoạn 1 / giai đoạn 2 | online (chỉ ở pilot) | Nhiệt độ S1 / S2 |
| Cảm biến sinh khối (VSS) S1 / S2 | bể giai đoạn 1 / giai đoạn 2 | hiện đo ở PTN (chỉ ở pilot) | VSS S1 / S2 |
| (thông số đặt, không có cảm biến) | công thức nguồn cấp / bơm cấp liệu S2 / định lượng chất chống bọt | thông số đặt | Tỷ lệ rỉ đường, HRT S2 (phòng thí nghiệm); liều chất chống bọt (pilot) |

Hiệu suất loại bỏ cần cả thiết bị phân tích phía trước và phía sau. Trong nhãn biểu đồ, thiết bị phân tích khí + lưu lượng kế được viết gọn là "gas sensor", và ", lab now" đánh dấu cảm biến chưa tồn tại (tín hiệu hiện vẫn là phân tích phòng thí nghiệm).

### Các giai đoạn vận hành (quy mô phòng thí nghiệm)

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

![Sản lượng qua các giai đoạn vận hành](results/sensor_design/lab_scale/operating_periods_timeline.png)

Phần A–D bên dưới là **quy mô phòng thí nghiệm** (kết quả trong [results/sensor_design/lab_scale/](results/sensor_design/lab_scale/)). Quy mô pilot nằm ở [Quy mô pilot](#quy-mô-pilot-phần-ad).

## A. Cảm biến online có thay thế được phân tích phòng thí nghiệm không? (soft sensor)

**Ý tưởng.** COD và đường mô tả tải hữu cơ được chuyển từ giai đoạn 1 sang giai đoạn 2. COD removal giai đoạn 2 được tính từ chính giá trị này: COD đầu vào giai đoạn 2 trong tệp Excel *chính là* COD đầu ra giai đoạn 1. Vì vậy không biết được hiệu suất loại bỏ giai đoạn 2 nếu không đo giữa hai bể. ("Liên hệ" theo ngày r = +0,83 từng báo cáo phần lớn là do cách tính này; xem [Liên hệ giữa hai giai đoạn và một điều chỉnh](#liên-hệ-giữa-hai-giai-đoạn-và-một-điều-chỉnh).) Tuy nhiên, các phép phân tích này chậm và thưa. Nếu các tín hiệu online rẻ tiền ước lượng được chúng, sẽ không cần cảm biến mới.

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

![Hiệu năng soft sensor](results/sensor_design/lab_scale/soft_sensor_performance.png)

**Cách đọc các biểu đồ theo thời gian** (`soft_sensor_<assay>.png`, ví dụ S1 Outlet COD bên dưới). Màu đen là kết quả phòng thí nghiệm, màu xanh là ước lượng của soft sensor khi giai đoạn đó bị để riêng ra, và nét đứt màu xám là kết quả phòng thí nghiệm gần nhất. Ước lượng chỉ dao động quanh giá trị trung bình (≈ 20 g/L). Nó bỏ lỡ các giá trị lúc khởi động (24–27 g/L) và bước nhảy lên ≈ 22,7 g/L sau ngày 70. Kết quả phòng thí nghiệm gần nhất theo được cả hai.

![Soft sensor S1 Outlet COD](results/sensor_design/lab_scale/soft_sensor_s1_outlet_cod.png)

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

![Liên hệ với HPR](results/sensor_design/lab_scale/good_range_association_HPR.png)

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

![Liên hệ với MPR](results/sensor_design/lab_scale/good_range_association_MPR.png)

**Cách đọc biểu đồ liên hệ.** Vòng tròn rỗng màu xám là tương quan trên toàn lần chạy; chấm đặc màu xanh có thanh là tương quan trong từng giai đoạn và khoảng tin cậy của nó. **Khoảng cách lớn giữa vòng rỗng và chấm đặc** nghĩa là tương quan trên toàn lần chạy đến từ xu hướng giữa các giai đoạn vận hành. COD removal, outlet COD và pH giai đoạn 2 là các ví dụ rõ ràng. Chỉ những chấm đặc có thanh không cắt qua 0 mới dùng được.

**Cách đọc biểu đồ giá trị** (`good_range_values_HPR.png`, `good_range_values_MPR.png`). Mỗi ô vẽ một biến (trục x) theo sản lượng (trục y). Các điểm có màu là những ngày thuộc 25 % sản lượng cao nhất, và dải tô màu là nửa giữa các giá trị của chúng. Tiêu đề ô cho biết mức độ bằng chứng, nên chỉ đọc dải giá trị ở những ô có tiêu đề "Candidate".

![Khoảng giá trị với MPR](results/sensor_design/lab_scale/good_range_values_MPR.png)

## C. Điều gì xảy ra ở mỗi lần thay đổi vận hành?

[operating_periods.csv](results/sensor_design/lab_scale/operating_periods.csv) cho sản lượng trung bình của từng giai đoạn, kèm khoảng tin cậy 95 % bằng bootstrap theo khối:

| Giai đoạn | HPR (L/L/d) | MPR (L/L/d) |
|---|---|---|
| Khởi động, 0 % | 6,74 (4,44–9,00) | 0,49 (0,34–0,65) |
| HRT S2 144 h | 8,98 (5,27–13,58) | **0,22** (0,16–0,34) |
| 20 % rỉ đường | 6,02 (4,75–7,27) | 0,78 (0,66–0,91) |
| 40 % rỉ đường | 6,66 (6,28–7,01) | 0,93 (0,85–0,99) |
| **60 %, pH S1 ≈ 6** | **8,61** (8,26–9,13) | 0,92 (0,84–0,98) |
| Sự cố đường cấp liệu | 2,06 (3 ngày) | 1,07 (3 ngày) |
| 60 %, pH S1 5,5 | **1,52** (1,19–1,91) | **1,21** (1,14–1,30) |

[operating_change_effects.csv](results/sensor_design/lab_scale/operating_change_effects.csv) so sánh 5 ngày sau mỗi thay đổi với 5 ngày trước đó:

![Tác động của các thay đổi vận hành](results/sensor_design/lab_scale/operating_change_effects.png)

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

![Mức độ quan trọng của tín hiệu cảm biến với HPR](results/sensor_design/lab_scale/feature_importance_HPR.png)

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

![Mức độ quan trọng của tín hiệu cảm biến với MPR](results/sensor_design/lab_scale/feature_importance_MPR.png)

**Độ tin cậy.** Thứ hạng này ở mức **trung bình** và hầu như không bị ảnh hưởng bởi nội suy:
- Bốn vị trí đầu giống hệt xếp hạng khi chỉ dùng ngày đo thực tế (ρ = +0,90).
- GRA và SHAP thống nhất một phần (ρ = +0,33).
- Mô hình rừng vẫn giữ được một phần khả năng dự đoán trên giai đoạn chưa thấy (R² 0,61).
- S2 Outlet COD lọt vào top 3 của cả hai phương pháp trong 94–100 % số lần lấy mẫu lại, và S2 COD removal trong 100 % (GRA). Tuy nhiên, phần B cho thấy liên hệ của chúng với MPR là do xu hướng của lần chạy và biến mất khi xét trong từng giai đoạn. Chúng **quan trọng để mô tả lần chạy này, nhưng chưa phải biến điều khiển đã được chứng minh**.
- S2 ORP lọt vào top 3 của SHAP trong mọi lần lấy mẫu lại, nhưng chỉ lọt vào top 3 của GRA trong 5 % số lần.

**Cách đọc biểu đồ SHAP** (`shap_beeswarm_HPR.png`, `shap_beeswarm_MPR.png`). Nhãn hàng ghi tín hiệu và, trong ngoặc vuông, cảm biến của nó. Mỗi chấm là một ngày (giá trị phân tích được nội suy như trên). Vị trí ngang cho biết tín hiệu đó làm ước lượng của mô hình tăng (sang phải) hay giảm (sang trái) bao nhiêu L/L/d; màu là giá trị của tín hiệu (đỏ cao, xanh thấp). Trong biểu đồ MPR, S2 ORP màu đỏ (ít âm hơn) nằm xa về bên trái: những ngày ORP ít âm hơn có ước lượng metan thấp hơn. Điều này khớp với chiều tìm được ở phần B.

![SHAP với MPR](results/sensor_design/lab_scale/shap_beeswarm_MPR.png)

### Thứ tự ưu tiên cảm biến

Các tín hiệu được gộp theo cảm biến vật lý có thể cung cấp chúng online ([sensor_priority.csv](results/sensor_design/lab_scale/sensor_priority.csv)). Hiệu suất loại bỏ cần cả thiết bị phân tích phía trước và phía sau, nên được tính cho cả hai. Quy tắc ưu tiên dùng đồng thời ba yếu tố:

1. **Mức độ quan trọng**: có tín hiệu nào của cảm biến nằm trong top 3 của HPR hoặc MPR không?
2. **Bằng chứng**: liên hệ của chính tín hiệu đó có đứng vững trong từng giai đoạn vận hành (phần B) không, hay chỉ đi theo xu hướng của lần chạy?
3. **Hiện trạng**: tín hiệu đó đã được đo online chưa, hay chỉ đo trong phòng thí nghiệm?

| Ưu tiên | Cảm biến (vị trí) | Hiện tại | Lý do |
|---|---|---|---|
| **1. Tích hợp trước** | **Thiết bị phân tích COD/đường giữa hai bể** (đầu ra giai đoạn 1 / đầu vào giai đoạn 2) | chỉ phòng thí nghiệm | S1 Sugar removal (HPR #1) và S1 Outlet sugar (HPR #2) đứng vững trong giai đoạn; các tín hiệu của nó chiếm 54 % tỷ lệ quan trọng của HPR và 35 % của MPR; phần A cho thấy chúng **không ước lượng được** từ các cảm biến hiện có; hiệu suất loại bỏ giai đoạn 2 được tính từ giá trị đầu ra của nó; cũng là ưu tiên 1 ở quy mô pilot |
| **1. Tích hợp trước** | **Thiết bị phân tích COD/đường ở nguồn cấp** (đầu vào giai đoạn 1) | chỉ phòng thí nghiệm | S1 Inlet sugar xếp hạng #3 với HPR và đứng vững trong giai đoạn; cần đi cùng thiết bị giữa hai bể để tính hiệu suất loại bỏ; các tín hiệu của nó chiếm 54 % tỷ lệ quan trọng của HPR |
| 2. Đã có online: dùng làm chỉ báo | Đầu dò ORP S2 | online | #1 với MPR cả khi có nội suy lẫn khi chỉ dùng ngày đo thực tế, đứng vững trong giai đoạn (yếu). Cần ghi liên tục, không chỉ một lần mỗi ngày |
| 3. Quan trọng nhưng do xu hướng | Thiết bị phân tích COD/đường đầu ra giai đoạn 2 | chỉ phòng thí nghiệm | Hạng #2/#3 với MPR, nhưng chỉ là xu hướng; cần kiểm chứng ở lần chạy tiếp theo trước khi dựa vào |
| 4. Ưu tiên thấp (theo quy tắc) | Đầu dò ORP S1 | online | Hạng #4 với HPR ở đây, nhưng **#1 khi chỉ dùng ngày đo thực tế** và đứng vững trong giai đoạn (ρ = −0,41). Đầu dò đã có sẵn, nên vẫn ghi liên tục; H3 vẫn kiểm tra nó |
| 4. Ưu tiên thấp | Đầu dò pH S1 | online | Hạng #6 với HPR; #1 theo GRA nhưng không có tín hiệu trong giai đoạn. pH nên được xem là giá trị đặt cần thử nghiệm (phần C, H2) |
| 4. Ưu tiên thấp | Thiết bị phân tích khí + lưu lượng kế S1 và S2, đầu dò pH S2 | online | Vẫn cần để đo sản lượng; ngoài ra ít bổ sung thông tin giải thích |

![Thứ tự ưu tiên cảm biến](results/sensor_design/lab_scale/sensor_priority.png)

**Ý nghĩa.** Ba góc nhìn độc lập cùng chỉ về một điểm đo:
- mức độ quan trọng theo GRA và SHAP (phần D);
- liên hệ trong từng giai đoạn (phần B);
- việc các soft sensor thất bại (phần A).

Điểm đo đó là **tải hữu cơ đi ra khỏi giai đoạn 1 và đi vào giai đoạn 2**. Nếu chỉ tích hợp được một cảm biến mới, đó nên là thiết bị phân tích COD (hoặc đường/tải hữu cơ) online **giữa hai bể**. Thêm một thiết bị thứ hai ở nguồn cấp thì tính được hiệu suất loại bỏ online. Cả hai đầu dò ORP hiện có nên được ghi với tần suất cao: ORP S2 là tín hiệu hàng đầu cho metan, còn ORP S1 là tín hiệu online hàng đầu cho hydro khi chỉ xét ngày đo thực tế.

Các thứ hạng này đến từ một lần chạy với 35 ngày phân tích thật; các ngày phân tích còn lại là giá trị nội suy. Chúng xác định thứ tự ưu tiên cho thí nghiệm tiếp theo (H1, H3, H6); chúng không chứng minh rằng cảm biến sẽ làm tăng sản lượng.

## Quy mô pilot: phần A–D

Hệ thống pilot gồm một bể sinh hydro 60 L và một bể sinh metan 550 L. Các sheet pilot bắt đầu bằng một lần khởi động thất bại kéo dài 5 ngày: nắp bể chưa được bịt kín, động cơ hồi lưu metan (M6) và bơm kiềm bị hỏng, và vi sinh được nuôi theo mẻ. Lần chạy chính thức bắt đầu khi động cơ được thay (`M6馬達完成更換，正式啟動`, ngày 0). **Chỉ phân tích lần chạy chính thức, ngày 0–28.** Các phép phân tích phòng thí nghiệm (COD, đường, VSS) được làm 2 ngày một lần: 15 ngày.

Những điểm riêng của pilot:
- **Tiêu đề cột khí.** Sheet giai đoạn 1 ghi cột khí là `CH4 conetnt` và `Methane production rate`. Giá trị thực chất là tỷ phần H₂ và sản lượng hydro (bể sinh axit ở pH ≈ 6, H₂ 31–52 %), nên được đọc theo đúng nghĩa đó. Việc sửa tên được ghi trong `provenance.json` (`header_corrections`).
- **Tín hiệu mới:** nhiệt độ bể ở cả hai giai đoạn (online, 36–38 °C) và VSS (sinh khối) ở cả hai giai đoạn (phân tích phòng thí nghiệm). Đơn vị VSS trong tệp Excel ghi là mg/L, nhưng giá trị (1,4–6 và 7,6–18) giống g/L hơn.
- **Không đo ở pilot:** tỷ phần CO₂, H₂ và N₂ trong khí giai đoạn 2, tỷ phần CO₂ giai đoạn 1, HRT giai đoạn 2, tỷ lệ rỉ đường.
- **Nguồn cấp không đổi.** Đường đầu vào là 20 g/L vào mọi ngày phân tích, nên không được xếp hạng. Khi đó Sugar removal giai đoạn 1 chỉ là đường đầu ra được đổi thang.
- **Chất chống bọt** là thông số đặt duy nhất thay đổi. Liều được suy ra từ ghi chú: 0, rồi 0,25 ml/L từ ngày 4, rồi 0,05 ml/L từ ngày 22.
- **Một giá trị ORP bất thường:** ORP S1 là −98 mV vào ngày 9 (các ngày khác từ −545 đến −420 mV), đúng ngày bể metan được bịt kín lại. Giá trị này được giữ lại vì không có ghi chú nào đánh dấu nó là lỗi, nhưng nó làm yếu mọi kết quả về ORP.

### Các giai đoạn vận hành của pilot

| Giai đoạn | Ngày | Ghi chú (sheet giai đoạn 1) | Chất chống bọt | pH S1 | pH S2 |
|---|---|---|---:|---:|---:|
| Khởi động, nắp bể rò rỉ | 0–11 | Khởi động chính thức (ngày 0). Nắp bể được bịt bằng silicon, hai lần bị áp suất khí làm bung, rồi được bịt lại bằng túi nhựa và băng keo (ngày 1–8). Lắp thêm bình tách khí–lỏng (ngày 2). Bể metan rò khí (ngày 9), đã sửa (ngày 10). Đã xử lý xong rò rỉ ở bể sinh hydro (`產氫槽漏液問氣確認處理完成`, ngày 11) | 0 → 0,25 ml/L (ngày 4) | 6,28 | 6,83 |
| Đã bịt kín, chống bọt 0,25 ml/L | 12–21 | — | 0,25 ml/L | 6,21 | 7,26 |
| Chống bọt 0,05 ml/L | 22–28 | Lượng khí và tỷ phần H₂ giảm; thấy hạt trắng đục trong mẫu cơ chất còn lại và mẫu VSS, nghi do chất chống bọt silicon; giảm chất chống bọt xuống 0,05 ml/L (ngày 22). Không thêm chất đệm NaHCO₃ (ngày 26) | 0,05 ml/L | 5,98 | 7,26 |

Chương trình kiểm tra mỗi ranh giới giai đoạn và mỗi thay đổi thông số so với ghi chú của đúng ngày đó trong lần chạy chính thức (`period_remark_checks` trong `provenance.json`).

![Sản lượng pilot qua các giai đoạn vận hành](results/sensor_design/pilot_scale/operating_periods_timeline.png)

### Pilot A. Soft sensor

Cùng phép thử như phần A của phòng thí nghiệm, với hai khác biệt. Mốc chia theo thời gian là ngày 20, vì lần chạy ngắn hơn. Phép thử "giai đoạn chưa thấy" chỉ để riêng ra được giai đoạn thứ hai và thứ ba: để riêng giai đoạn đầu sẽ chỉ còn dưới 10 ngày để hiệu chỉnh.

| Chỉ tiêu | Giai đoạn chưa thấy (9 ngày) | Sau ngày 20 (4 ngày) |
|---|---:|---:|
| S1 Outlet sugar | **0,64** (RF) | **0,57** (RF) |
| S1 Sugar removal | **0,63** (RF) | **0,58** (RF) |
| S1 Outlet COD | 1,03 (Ridge) | 1,58 (Ridge) |
| S1 COD removal | 0,98 (Ridge) | 1,01 (Ridge) |
| S2 Outlet COD | 1,12 (RF) | 2,74 (Ridge) |
| S2 COD removal | 1,33 (RF) | 2,65 (Ridge) |

(Tỷ số MAE so với kết quả phòng thí nghiệm gần nhất; dưới 1 nghĩa là soft sensor tốt hơn. Chỉ dùng đầu vào online: 0,60–0,68 với đường đầu ra và Sugar removal, ≥ 1,07 với mọi chỉ tiêu COD.)

**Ý nghĩa.** Với **COD**, pilot lặp lại kết quả của phòng thí nghiệm: các cảm biến online không thay thế được thiết bị phân tích. Với **đường đầu ra** giai đoạn 1, mô hình rừng tốt hơn giá trị phòng thí nghiệm đã cũ. Ước lượng của nó dựa vào tỷ phần H₂ giai đoạn 1, tỷ phần CH₄ giai đoạn 2 và liều chất chống bọt (`soft_sensor_drivers.csv`). Đây là một gợi ý đáng kiểm tra lại, chưa phải kết quả: nó chỉ dựa trên 4–9 ngày, và đường đầu ra hầu như không đổi sau khởi động (1,7–2,8 g/L), nên mốc "kết quả gần nhất" bị phạt chủ yếu vì giá trị 5,7 g/L của ngày 0.

![Hiệu năng soft sensor ở pilot](results/sensor_design/pilot_scale/soft_sensor_performance.png)

### Pilot B. Khoảng giá trị tốt

Cùng phương pháp như phần B của phòng thí nghiệm, với 3 giai đoạn vận hành và 15 ngày phân tích, nên khoảng tin cậy rộng.

| Mục tiêu | Tín hiệu | ρ trong giai đoạn (khoảng 95 %) | ρ toàn lần chạy | Mức | Dải của ngày sản lượng cao (nửa giữa) |
|---|---|---:|---:|---|---|
| HPR | **pH S1** | +0,29 (+0,08 đến +0,51) | +0,55 | Ứng viên | pH 6,20–6,35 |
| HPR | **VSS S1** | +0,64 (+0,16 đến +0,69) | +0,34 | Ứng viên | 5,2–5,7 |
| HPR | ORP S1 | −0,31 (−0,57 đến +0,10) | −0,19 | Yếu (cùng chiều với phòng thí nghiệm) | — |
| HPR | S1 COD removal | +0,51 (−0,12 đến +0,53) | +0,50 | Chỉ là xu hướng | — |
| HPR | S1 Outlet COD | −0,50 (−0,53 đến +0,05) | −0,50 | Chỉ là xu hướng | — |
| HPR | Nhiệt độ S1, đường đầu ra, Sugar removal, COD đầu vào | \|ρ\| ≤ 0,31, khoảng tin cậy chứa 0 | | Yếu | — |
| MPR | **pH S2** | +0,51 (+0,21 đến +0,86) | +0,76 | Ứng viên | pH 7,26–7,29 |
| MPR | **S1 Outlet COD** | +0,56 (+0,14 đến +0,71) | +0,71 | Ứng viên | 24,6–24,9 g/L |
| MPR | pH S1 | −0,20 (−0,50 đến −0,03) | −0,48 | Ứng viên (yếu) | — |
| MPR | S2 Sugar removal | −0,42 (−0,74 đến −0,04) | +0,42 | Ngược xu hướng | — |
| MPR | S2 COD removal, S2 Outlet COD, VSS S2, đường đầu ra S1 | | | Chỉ là xu hướng | — |
| MPR | ORP S2, nhiệt độ S2, HPR | \|ρ\| ≤ 0,34, khoảng tin cậy chứa 0 | | Yếu | — |

![Liên hệ với HPR ở pilot](results/sensor_design/pilot_scale/good_range_association_HPR.png)

**Ý nghĩa.** Ở pilot, **pH** mang tín hiệu theo ngày rõ nhất ở cả hai giai đoạn, và **sinh khối** (VSS) giai đoạn 1 đi cùng sản lượng hydro. Nhiệt độ được giữ ở 36–38 °C và không cho thấy liên hệ nào. Chiều của ORP khớp với phòng thí nghiệm (càng âm ↔ càng nhiều H₂), nhưng ở đây không có ý nghĩa thống kê.

### Pilot C. Các thay đổi vận hành

| Giai đoạn | HPR (L/L/d) | MPR (L/L/d) |
|---|---|---|
| Khởi động, nắp rò rỉ (0–11) | 3,36 (2,54–4,27) | 0,36 (0,26–0,52) |
| Đã bịt kín, chống bọt 0,25 ml/L (12–21) | **4,66** (4,11–5,36) | 0,66 (0,57–0,75) |
| Chống bọt 0,05 ml/L (22–28) | 2,65 (2,54–2,67) | **0,78** (0,77–0,81) |

| Thay đổi | Thay đổi HPR (5 ngày sau − trước) | Thay đổi MPR | Lưu ý |
|---|---|---|---|
| Bịt kín nắp bể (ngày 12) | **+2,10** (+1,65 đến +3,55), +67 % | +0,11 (−0,07 đến +0,18) | Trước đó khí thoát qua chỗ rò, nên một phần mức tăng là do **đo lại được đầy đủ**, không phải sinh nhiều hơn |
| Chống bọt 0,25 → 0,05 ml/L (ngày 22) | −1,49 (−1,86 đến −1,36), −36 % | +0,06 | HPR đã giảm từ ngày 14 (6,3 → 3,4 L/L/d đến ngày 21). Ghi chú cho biết liều được giảm *vì* khí và H₂ giảm, nên đây không phải tác động của việc giảm liều. HPR không hồi phục trong 7 ngày sau đó |
| Không thêm chất đệm NaHCO₃ (ngày 26) | −0,14 (−0,36 đến +0,10) | −0,02 | Không thấy tác động trong 3 ngày còn lại |

![Tác động của các thay đổi vận hành ở pilot](results/sensor_design/pilot_scale/operating_change_effects.png)

**Ý nghĩa.** Bài học chính của pilot là về **thiết bị**: độ kín của nắp và đường khí quyết định những gì đo được. Sản lượng hydro cũng giảm từ ngày 14 trong lúc chất chống bọt (dầu silicon) được thêm ở 0,25 ml/L, và có hạt trắng trong mẫu. Việc chất chống bọt có kìm hãm sinh hydro hay không là một giả thuyết cần kiểm tra (H8); lần chạy này không tách được nó khỏi yếu tố thời gian. Sản lượng metan tăng đều trong suốt lần chạy, giống giai đoạn khởi động ở phòng thí nghiệm.

### Pilot D. Mức độ quan trọng của tín hiệu cảm biến (GRA + SHAP)

Cùng phương pháp như phần D của phòng thí nghiệm: các phép phân tích được nội suy tuyến tính theo bài báo mẫu, cho 29 ngày (15 ngày đo, 14 ngày nội suy). Đường đầu vào không đổi nên bị loại.

| Hạng | Tín hiệu (HPR) | Cảm biến | Tỷ lệ | GRA | SHAP | Hạng khi chỉ dùng ngày đo | Đứng vững (B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **S1 COD removal** | thiết bị ở nguồn cấp + giữa hai bể (hiện đo ở PTN) | 17,4 % | 2 | 1 | 2 | — (xu hướng) |
| 2 | **pH S1** | đầu dò pH S1 (online) | 16,2 % | 1 | 2 | 1 | ✓ |
| 3 | **VSS S1** | cảm biến sinh khối (VSS) S1 (hiện đo ở PTN) | 12,1 % | 5 | 3 | 5 | ✓ |
| 4 | S1 Outlet COD | thiết bị giữa hai bể (hiện đo ở PTN) | 11,1 % | 3 | 4 | 3 | — (xu hướng) |
| 5 | Nhiệt độ S1 | đầu dò nhiệt độ S1 (online) | 9,7 % | 4 | 6 | 4 | — |
| 6–9 | S1 Inlet COD, Outlet sugar, ORP, Sugar removal | | 7,9–9,7 % | | | | |

| Hạng | Tín hiệu (MPR) | Cảm biến | Tỷ lệ | GRA | SHAP | Hạng khi chỉ dùng ngày đo | Đứng vững (B) |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | **pH S2** | đầu dò pH S2 (online) | 17,2 % | 2 | 1 | 1 | ✓ |
| 2 | **S1 Outlet COD** | thiết bị giữa hai bể (hiện đo ở PTN) | 10,2 % | 3 | 2 | 3 | ✓ |
| 3 | VSS S2 | cảm biến sinh khối (VSS) S2 (hiện đo ở PTN) | 9,7 % | 1 | 5 | 2 | — (xu hướng) |
| 4 | S2 COD removal | thiết bị giữa hai bể + đầu ra S2 (hiện đo ở PTN) | 9,7 % | 4 | 3 | 4 | — (xu hướng) |
| 5–11 | pH S1, ORP S2, S2 Outlet COD, nhiệt độ S2, S2 Sugar removal, HPR, S1 Outlet sugar | | 7,0–8,1 % | | | | |

(PTN = phòng thí nghiệm.)

![Mức độ quan trọng với HPR ở pilot](results/sensor_design/pilot_scale/feature_importance_HPR.png)

**Độ tin cậy.**
- **HPR.** GRA và SHAP thống nhất tốt (ρ = +0,85), và thứ tự hầu như không phụ thuộc vào nội suy (ρ = +0,88 so với thứ tự khi chỉ dùng ngày đo). Nhưng mô hình rừng thất bại trên giai đoạn chưa thấy (R² −0,63). pH S1 lọt vào top 3 trong 98 % (GRA) và 82 % (SHAP) số lần lấy mẫu lại bootstrap, và S1 Outlet COD trong 82 % / 56 %.
- **MPR.** GRA và SHAP thống nhất một phần (+0,54), và thứ tự ổn định khi so với trường hợp không nội suy (+0,90). Mô hình rừng thất bại trên giai đoạn chưa thấy (R² −0,16). pH S2 lọt vào top 3 trong 86 % / 90 % số lần lấy mẫu lại.

### Thứ tự ưu tiên cảm biến ở pilot

| Ưu tiên | Cảm biến | Hiện tại | Lý do |
|---|---|---|---|
| **1. Tích hợp trước** | **Thiết bị phân tích COD/đường giữa hai bể** | chỉ phòng thí nghiệm | S1 COD removal hạng #1 với HPR, S1 Outlet COD hạng #2 với MPR và đứng vững trong giai đoạn; các tín hiệu của nó chiếm 44 % tỷ lệ quan trọng của HPR và 34 % của MPR |
| **1. Tích hợp trước** | **Cảm biến sinh khối (VSS) giai đoạn 1** | chỉ phòng thí nghiệm | VSS S1 hạng #3 với HPR và đứng vững trong giai đoạn (ρ = +0,64) |
| 2. Đã có online: dùng làm chỉ báo | Đầu dò pH S1, đầu dò pH S2 | online | Hạng #2 với HPR và #1 với MPR, cả hai đều đứng vững trong giai đoạn. Cần ghi liên tục |
| 3. Quan trọng nhưng do xu hướng | Thiết bị phân tích COD/đường ở nguồn cấp, cảm biến sinh khối (VSS) S2 | chỉ phòng thí nghiệm | Nằm trong top 3 nhưng chỉ theo xu hướng của lần chạy. Nguồn cấp không đổi trong lần chạy này, nên thiết bị ở nguồn cấp chưa được kiểm tra đúng mức |
| 4. Ưu tiên thấp | Thiết bị phân tích đầu ra S2, đầu dò nhiệt độ, đầu dò ORP, thiết bị phân tích khí + lưu lượng kế | | Không nằm trong top 3 |

![Thứ tự ưu tiên cảm biến ở pilot](results/sensor_design/pilot_scale/sensor_priority.png)

Mọi tệp kết quả pilot có cùng tên với tệp của phòng thí nghiệm, trong [results/sensor_design/pilot_scale/](results/sensor_design/pilot_scale/), kể cả bộ dữ liệu theo dõi [sensor_dataset.xlsx](results/sensor_design/pilot_scale/sensor_dataset.xlsx).

## Quy mô phòng thí nghiệm và quy mô pilot

Tệp: [results/sensor_design/scale_comparison/](results/sensor_design/scale_comparison/). Mọi so sánh đều mang tính mô tả. Mỗi quy mô chỉ có một lần chạy, với nguồn cấp, thời gian và các sự kiện vận hành khác nhau, nên **không thể quy khác biệt giữa hai cột chỉ cho quy mô**.

### Hai lần chạy khác nhau thế nào về thiết kế và vận hành

| | Quy mô phòng thí nghiệm | Quy mô pilot |
|---|---|---|
| Bể phản ứng (thể tích làm việc) | 2 L + 2 L | 60 L + 550 L (lớn hơn 30 lần và 275 lần) |
| Thể tích giai đoạn 2 / giai đoạn 1 | 1 | 9,2 (với cùng lưu lượng, chất lỏng lưu lại ở giai đoạn 2 lâu hơn khoảng 9 lần so với giai đoạn 1; HRT của pilot không được ghi lại) |
| Lần chạy được phân tích | một lần chạy, ngày 0–80 (81 ngày) | lần chạy chính thức, ngày 0–28 (29 ngày), sau một lần khởi động thất bại 5 ngày |
| Số ngày có phân tích | 35 (2 ngày một lần) | 15 (2 ngày một lần) |
| Nguồn cấp | tỷ lệ rỉ đường tăng theo bậc 0 → 20 → 40 → 60 %; đường đầu vào 16,7–30,0 g/L, COD đầu vào 20,6–29,0 g/L | không đổi: đường đầu vào 20 g/L, COD đầu vào 28,3–29,8 g/L |
| Những gì thay đổi trong lần chạy | HRT giai đoạn 2 (60 → 144 → 64 h), tỷ lệ rỉ đường, giá trị pH đặt giai đoạn 1 (6 → 5,5), sự cố đường cấp liệu | thiết bị: bịt kín nắp bể; liều chất chống bọt (0,25 → 0,05 ml/L); một lần không thêm chất đệm |
| Tín hiệu chỉ có ở quy mô này | tỷ phần CO₂ S1; tỷ phần H₂, CO₂, N₂ S2; HRT S2; tỷ lệ rỉ đường | nhiệt độ S1 và S2 (trung vị 37,2 °C); VSS S1 và S2; liều chất chống bọt |
| Sự cố vận hành | ống thoát khí chưa nối (ngày 58), sự cố đường cấp liệu (ngày 66) | rò rỉ ở nắp và gioăng (ngày 1–11), bể metan rò khí (ngày 9), tạo bọt và chất chống bọt |

[scale_design.csv](results/sensor_design/scale_comparison/scale_design.csv) liệt kê các thông tin này như được tính từ dữ liệu.

### Giá trị đo được khác nhau thế nào

Trung vị trên mỗi lần chạy. Cột "Phòng thí nghiệm, 29 ngày đầu" dùng lần chạy phòng thí nghiệm ở cùng "tuổi" với lần chạy pilot (cả hai đang khởi động). Bảng đầy đủ, kèm tứ phân vị và tỷ lệ giá trị pilot nằm trong khoảng của phòng thí nghiệm: [scale_signal_comparison.csv](results/sensor_design/scale_comparison/scale_signal_comparison.csv).

| Tín hiệu | Phòng thí nghiệm, cả lần chạy | Phòng thí nghiệm, 29 ngày đầu | Pilot | Nhận xét |
|---|---:|---:|---:|---|
| HPR (L/L/d) | 6,71 | 5,70 | **3,40** | Pilot sinh khoảng một nửa lượng hydro trên mỗi lít bể, kể cả ở cùng tuổi lần chạy |
| Tỷ phần H₂ S1 (%) | 38,2 | 44,2 | 38,1 | Chất lượng khí tương tự; pilot sinh ít khí hơn trên mỗi lít |
| MPR (L/L/d) | 0,89 | 0,44 | **0,59** | Cao hơn phòng thí nghiệm ở cùng tuổi, thấp hơn mức khi đã ổn định |
| Tỷ phần CH₄ S2 (%) | 64,2 | 67,7 | **52,7** | Tỷ phần metan trong biogas pilot thấp hơn rõ rệt |
| pH S1 | 5,97 | 5,97 | 6,15 | Giai đoạn 1 của pilot ít axit hơn một chút |
| pH S2 | 7,38 | 7,23 | 7,22 | Tương tự ở cùng tuổi |
| ORP S1 (mV) | −529 | −536 | **−465** | Giai đoạn 1 của pilot kém khử hơn rõ rệt |
| ORP S2 (mV) | −521 | −501 | −497 | Tương tự ở cùng tuổi |
| COD đầu vào S1 (g/L) | 23,4 | 24,3 | 28,9 | Nguồn cấp pilot đậm đặc hơn |
| S1 COD removal (%) | 12,1 | 13,7 | 16,0 | Tương tự, đều thấp |
| S1 Sugar removal (%) | 95,2 | 89,3 | 89,9 | Tương tự ở cùng tuổi |
| S2 COD removal (%) | 63,5 | 37,5 | **24,7** | Giai đoạn 2 của pilot loại bỏ ít COD hơn nhiều |
| S2 Sugar removal (%) | 81,6 | 83,6 | **42,2** | … và chỉ khoảng một nửa lượng đường nó nhận được |
| COD đầu ra S2 (g/L) | 7,3 | 14,5 | **18,3** | Tải hữu cơ đi ra khỏi pilot lớn hơn nhiều |

![Phân bố tín hiệu, phòng thí nghiệm và pilot](results/sensor_design/scale_comparison/scale_signal_comparison.png)

![Sản lượng trên mỗi lít, phòng thí nghiệm và pilot](results/sensor_design/scale_comparison/scale_production_timeline.png)

**Nhận xét.** Giai đoạn 1 hoạt động tương tự ở cả hai quy mô: cùng tỷ phần H₂, Sugar removal và COD removal tương tự. Nhưng pilot sinh ít hydro hơn trên mỗi lít và kém khử hơn (ORP cao hơn khoảng 70 mV). Giai đoạn 2 là nơi hai quy mô khác nhau nhiều nhất. Dù bể giai đoạn 2 lớn gấp 9 lần bể giai đoạn 1, bể metan pilot chuyển hóa ít tải hơn nhiều: khoảng một nửa Sugar removal và 40 % COD removal so với bể phòng thí nghiệm đã ổn định, và tỷ phần CH₄ thấp hơn. Các nguyên nhân có thể là vi sinh sinh metan còn non (29 ngày), khả năng khuấy trộn của bể lớn, và rò khí trong lúc khởi động. Dữ liệu không tách được các nguyên nhân này.

### Kết quả nào lặp lại từ phòng thí nghiệm sang pilot

| Kết quả | Phòng thí nghiệm | Pilot | Lặp lại? |
|---|---|---|---|
| Cảm biến online không thay thế được thiết bị phân tích **COD** (A) | có | có | **Có** |
| Cảm biến online không thay thế được thiết bị phân tích **đường** (A) | có | không: mô hình rừng tốt hơn kết quả gần nhất trên 4–9 ngày | Chưa rõ |
| ORP S1 càng âm ↔ càng nhiều H₂ (B) | đứng vững trong giai đoạn (ρ = −0,41) | cùng chiều, không có ý nghĩa (ρ = −0,31) | Chỉ cùng chiều |
| S2 Sugar removal ↔ MPR trong giai đoạn (B) | âm | âm | **Có** (liên hệ duy nhất có ý nghĩa ở cả hai quy mô) |
| pH ↔ sản lượng trong giai đoạn (B) | yếu hoặc chỉ là xu hướng | đứng vững ở cả hai giai đoạn | Không: chỉ ở pilot |
| Thứ tự quan trọng của các tín hiệu chung (D) | — | — | **Không.** Độ thống nhất thứ hạng ρ = −0,64 (HPR, 7 tín hiệu chung), −0,07 (MPR, 9 tín hiệu chung) |
| Thiết bị phân tích COD/đường giữa hai bể là ưu tiên 1 | có | có | **Có** |
| Thiết bị ở nguồn cấp là ưu tiên 1 | có | 3 (nguồn cấp không đổi nên không thể cho thấy tác động) | Chưa được kiểm tra ở pilot |
| Đầu dò ORP S2 là chỉ báo metan chính | MPR #1 | MPR #6 | Không |

Chi tiết: [scale_association_comparison.csv](results/sensor_design/scale_comparison/scale_association_comparison.csv), [scale_importance_comparison.csv](results/sensor_design/scale_comparison/scale_importance_comparison.csv), [scale_sensor_priority.csv](results/sensor_design/scale_comparison/scale_sensor_priority.csv), [scale_soft_sensor_comparison.csv](results/sensor_design/scale_comparison/scale_soft_sensor_comparison.csv).

![Thứ hạng quan trọng, phòng thí nghiệm và pilot](results/sensor_design/scale_comparison/scale_importance_comparison.png)

**Cách đọc biểu đồ thứ hạng.** Mỗi đường nối thứ hạng của một tín hiệu ở phòng thí nghiệm (trái) với thứ hạng ở pilot (phải), trong số các tín hiệu được đo ở cả hai nơi. Các đường song song nghĩa là thứ tự được giữ nguyên. Các đường cắt nhau, như ở đây, nghĩa là thứ tự không được giữ.

### Liên hệ giữa hai giai đoạn và một điều chỉnh

[scale_cross_stage_links.csv](results/sensor_design/scale_comparison/scale_cross_stage_links.csv) cho các liên hệ cùng ngày giữa hai giai đoạn trên những ngày có đo:

| Liên hệ | r phòng thí nghiệm (mức / thay đổi) | r pilot (mức / thay đổi) |
|---|---:|---:|
| COD đầu ra S1 ↔ S2 COD removal | −0,01 / **+0,79** | +0,39 / −0,03 |
| Đường đầu ra S1 ↔ S2 Sugar removal | +0,64 / +0,55 | +0,79 / +0,92 |
| HPR ↔ MPR | −0,38 / +0,02 | −0,08 / +0,05 |

**Điều chỉnh so với các phiên bản trước của tài liệu này.** Tương quan "thay đổi" ở phòng thí nghiệm giữa COD đầu ra giai đoạn 1 và COD removal giai đoạn 2 (+0,83 trong phân tích kết hợp, +0,79 ở đây) từng được mô tả là liên hệ theo ngày mạnh nhất giữa hai giai đoạn. **Phần lớn liên hệ đó là do cách tính.** Ở cả hai quy mô, COD và đường đầu vào giai đoạn 2 trong tệp Excel *chính là* giá trị đầu ra giai đoạn 1. Vì vậy hiệu suất loại bỏ giai đoạn 2 = 100 × (1 − đầu ra S2 / đầu ra S1) chứa sẵn số đo của giai đoạn 1. Liên hệ này vẫn quan trọng cho thiết kế cảm biến: không tính được hiệu suất loại bỏ giai đoạn 2 nếu không đo giữa hai bể. Nhưng nó không phải bằng chứng độc lập rằng hai giai đoạn phản ứng với nhau, và nó không xuất hiện ở quy mô pilot.

### Ý nghĩa cho thiết kế cảm biến

1. **Phép đo tải hữu cơ giữa hai bể** là cảm biến ưu tiên 1 duy nhất ở cả hai quy mô. Đây cũng là điểm đo duy nhất cho biết cả mức chuyển hóa của giai đoạn 1 lẫn tải đi vào giai đoạn 2. Nó vẫn là cảm biến cần tích hợp đầu tiên.
2. **Thứ hạng là đặc thù của từng lần chạy.** Tín hiệu nào đứng thứ 1 hay thứ 3 đã thay đổi hoàn toàn giữa hai lần chạy. Hãy dùng phần D để chọn những gì cần *thử nghiệm*, không phải để khẳng định một thứ tự.
3. **Thêm phép đo sinh khối và giữ phép đo nhiệt độ ở pilot.** Pilot cho thấy VSS giai đoạn 1 đi cùng sản lượng hydro trong từng giai đoạn. VSS và nhiệt độ không được ghi ở phòng thí nghiệm, nên đây là thông tin mới mà chỉ pilot cung cấp.
4. **Ghi pH và ORP liên tục ở cả hai giai đoạn.** pH là chỉ báo rõ nhất ở pilot, ORP là chỉ báo rõ nhất ở phòng thí nghiệm. Cả hai đều rẻ, đã được lắp, nhưng hiện chỉ ghi một lần mỗi ngày.
5. **Ở quy mô pilot, thiết bị phải ổn trước.** Việc bịt kín nắp làm sản lượng hydro đo được thay đổi 67 %. Quy trình pilot tiếp theo nên có bước kiểm tra độ kín khí (và một cờ "dữ liệu tin cậy" dựa trên ghi chú), trước mọi so sánh cảm biến.

## Giả thuyết cần kiểm tra trong lần chạy tiếp theo

Mỗi dòng là một điều dữ liệu hiện tại *gợi ý*, được diễn đạt thành một thí nghiệm có đối chứng. Mỗi giả thuyết, cùng với phương pháp phân tích của nó, cần được ghi lại **trước khi** lần chạy tiếp theo bắt đầu, để việc xác nhận không bị ảnh hưởng bởi kết quả.

| # | Giả thuyết | Thí nghiệm đề xuất | Bằng chứng hỗ trợ ở đây |
|---|---|---|---|
| H1 | Một phép đo tải hữu cơ online (COD hoặc đường) ở đầu ra giai đoạn 1 / đầu vào giai đoạn 2 mang thông tin mà các cảm biến hiện tại không có | Lắp đặt song song với phân tích phòng thí nghiệm hằng ngày; so sánh với giá trị phòng thí nghiệm, và kiểm tra xem nó có cải thiện dự báo MPR ngày hôm sau so với [mốc của mô hình kết hợp](COUPLED_TIMESERIES.md) không | Phần A: không soft sensor nào tốt hơn kết quả phòng thí nghiệm gần nhất. Phần D: cảm biến được ưu tiên số 1 theo GRA/SHAP (S1 Sugar removal hạng #1 với HPR). Pilot: cùng thiết bị này là ưu tiên 1; soft sensor cho COD cũng thất bại ở đó |
| H2 | Ở 60 % rỉ đường, pH giai đoạn 1 bằng 6,0 cho nhiều H₂ hơn pH 5,5 (pilot: pH giai đoạn 1 cao hơn trong khoảng 5,8–6,5 đi cùng nhiều H₂ hơn) | Xen kẽ các khối pH 6,0 / 5,5, mỗi khối ≥ 7 ngày, không thay đổi thiết bị; lặp lại mỗi mức ít nhất hai lần | Phần C: 8,6 so với 1,5 L/L/d, nhưng lẫn với sự cố đường cấp liệu. Pilot B: ρ trong giai đoạn = +0,29 với pH S1, và pH S1 hạng #2 với HPR |
| H3 | ORP giai đoạn 1 càng âm thì sản lượng H₂ càng cao | Ghi ORP liên tục; kiểm tra xem ORP có đi trước thay đổi của HPR không (vài giờ đến 1 ngày) | Phần B: ρ trong giai đoạn = −0,41. Phần D: hạng #1 với HPR khi chỉ dùng ngày đo thực tế, #4 khi có nội suy. Pilot: cùng chiều (ρ = −0,31), không có ý nghĩa |
| H4 | Nguồn cấp đậm đặc hơn (đường/COD đầu vào) làm tăng H₂ trong cùng một điều kiện vận hành | Thay đổi nồng độ nguồn cấp theo bậc có kế hoạch, giữ nguyên tỷ lệ rỉ đường và pH | Phần B: ρ trong giai đoạn = +0,39 (đường), +0,28 (COD) |
| H5 | Chuyển hóa H₂ thấp ở giai đoạn 1 làm tăng CH₄ ở giai đoạn 2 (cơ chất chuyển sang) | Chủ động thay đổi mức chuyển hóa ở giai đoạn 1 và đo cân bằng năng lượng của cả hai giai đoạn, có ghi thể tích bể | Phần C: MPR cao nhất (1,21) trong giai đoạn HPR thấp; outlet sugar giai đoạn 1 là 3,4–5,5 g/L |
| H6 | ORP giai đoạn 2 càng âm thì sản lượng CH₄ càng cao | Như H3, áp dụng cho giai đoạn 2 | Phần B: ρ trong giai đoạn = −0,24, tín hiệu yếu. Phần D: hạng #1 với MPR (SHAP). Pilot: không có ý nghĩa, hạng #6 với MPR |
| H7 | Sinh khối (VSS) giai đoạn 1 là chỉ báo của sản lượng hydro, và một cảm biến sinh khối online (ví dụ chất rắn lơ lửng hoặc độ đục) có thể theo dõi nó | Đo VSS hằng ngày song song với một cảm biến sinh khối online ứng viên ở pilot | Pilot B: ρ trong giai đoạn = +0,64; pilot D: hạng #3 với HPR, cảm biến ưu tiên 1. Không được đo ở phòng thí nghiệm |
| H8 | Chất chống bọt silicon ở 0,25 ml/L kìm hãm sinh hydro | Xen kẽ các liều chống bọt (ví dụ 0 / 0,05 / 0,25 ml/L) theo khối ≥ 7 ngày, nguồn cấp không đổi, nắp bể kín | Pilot C: HPR giảm từ 6,3 xuống 3,4 L/L/d trong ngày 14–21 ở 0,25 ml/L; có hạt trắng trong mẫu; không hồi phục trong 7 ngày ở 0,05 ml/L. Lẫn với yếu tố thời gian |
| H9 | Hiệu quả giai đoạn 2 ở quy mô pilot bị giới hạn bởi thời gian khởi động, không phải bởi thiết kế | Chạy pilot ≥ 60 ngày với nguồn cấp không đổi và so COD removal, tỷ phần CH₄ giai đoạn 2 với giá trị ổn định của phòng thí nghiệm (64 %, 64 %) | So sánh hai quy mô: COD removal S2 của pilot là 25 % và tỷ phần CH₄ là 53 % sau 29 ngày; phòng thí nghiệm ở cùng tuổi là 38 % và 68 % |

Với sáng chế, kết quả hữu ích sẽ là một **phương pháp hoặc hệ thống** kết hợp các điểm trên. Ví dụ: một phép đo tải hữu cơ online giữa hai giai đoạn, cộng với một quy tắc điều khiển (pH, nguồn cấp hoặc HRT), được chứng minh qua nhiều lần chạy lặp lại là cải thiện sản lượng hydro, metan hoặc tổng năng lượng so với vận hành thông thường. Dữ liệu hiện tại tạo cơ sở cho thiết kế đó, nhưng chưa chứng minh nó. Hãy trao đổi kế hoạch với luật sư sáng chế hoặc bộ phận chuyển giao công nghệ trước khi công bố hay trình bày các kết quả này.

## Hạn chế

- **Mỗi quy mô một lần chạy.** Lần chạy phòng thí nghiệm và lần chạy pilot khác nhau về nguồn cấp, thời gian và sự kiện, nên khác biệt giữa hai quy mô không chỉ do quy mô. Trong mỗi lần chạy, mỗi thay đổi vận hành chỉ xảy ra một lần, theo một thứ tự cố định và cùng với sự trôi qua của thời gian. Giá trị trung bình theo giai đoạn và chênh lệch trước/sau không phải là tác động nhân quả.
- **Phân tích phòng thí nghiệm thưa.** COD và đường có 35 ngày quan sát ở lần chạy phòng thí nghiệm (1–8 ngày mỗi giai đoạn) và 15 ngày ở pilot (4–6 ngày mỗi giai đoạn). Khoảng tin cậy trong giai đoạn của chúng rộng, và rất rộng ở pilot.
- **Lần chạy pilot ngắn.** 29 ngày, 3 giai đoạn vận hành, chỉ trong thời kỳ khởi động. Phép thử soft sensor "giai đoạn chưa thấy" ở pilot chỉ để riêng ra được 2 trong 3 giai đoạn, và mô hình rừng thất bại trên giai đoạn chưa thấy với cả hai mục tiêu. Pilot hoàn toàn không đủ dữ liệu cho dự báo kết hợp ngày hôm sau ([COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md)).
- **Rò rỉ ở pilot.** Trong ngày 1–11 khí thoát qua nắp bể bị rò, nên sản lượng đo được thấp hơn thực tế. Những ngày này được giữ lại như một giai đoạn vận hành, không bị loại bỏ.
- **Giả định về tiêu đề cột ở pilot.** Các cột khí giai đoạn 1 của pilot được đọc là H₂ dù sheet ghi CH₄; cần xác nhận với người làm thí nghiệm.
- **Giá trị phân tích được nội suy ở phần D.** Theo bài báo mẫu, phần D điền 43–44 ngày phân tích bằng đường thẳng nối giữa các lần đo. Các giá trị này không phải số đo. Chúng làm trơn chuỗi và có thể khiến SHAP ưu ái các tín hiệu phân tích (so sánh với `rank_measured_only`). Điểm kiểm tra bỏ-một-giai-đoạn của mô hình rừng cũng hơi lạc quan, vì các giá trị được điền gần ranh giới giai đoạn vay thông tin từ giai đoạn bên cạnh.
- **Chỉ xét cùng ngày.** Phần B, C và D dùng giá trị cùng ngày. Ảnh hưởng có độ trễ từ giai đoạn 1 sang giai đoạn 2 được xét trong [COUPLED_TIMESERIES.md](COUPLED_TIMESERIES.md).
- **Khoảng tin cậy bootstrap** coi các khối 3 ngày là độc lập và không tính đến việc chọn ngưỡng hay chọn giai đoạn. Chỉ nên xem chúng mang tính thăm dò.
- **GRA và SHAP chỉ mang tính mô tả.** Ở phòng thí nghiệm, cả hai chạy trên 78–79 ngày (35 ngày có phân tích thật), ở pilot trên 29 ngày (15 ngày đo). Mô hình rừng không áp dụng được cho giai đoạn chưa thấy ở phòng thí nghiệm (HPR) và ở pilot (cả hai mục tiêu), và các thứ hạng không lặp lại giữa hai quy mô. Thứ hạng là mức độ quan trọng *trong lần chạy này*, không phải tác động nhân quả.
- **Thông số vận hành chỉ thay đổi giữa các giai đoạn.** Tỷ lệ rỉ đường và HRT không đánh giá được trong từng giai đoạn, vì vậy chúng chỉ xuất hiện ở phần C.

## Danh sách tệp

`lab_scale/` và `pilot_scale/` chứa cùng các tệp (liệt kê bên dưới). `scale_comparison/` chứa `scale_design.csv`, `scale_signal_comparison.csv`/`.png`, `scale_production_timeline.png`, `scale_cross_stage_links.csv`, `scale_importance_comparison.csv`/`.png`, `scale_association_comparison.csv`, `scale_sensor_priority.csv` và `scale_soft_sensor_comparison.csv`.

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

Mã nguồn: [hydrogen_gra/sensor_design.py](hydrogen_gra/sensor_design.py), [sensor_importance.py](hydrogen_gra/sensor_importance.py) (phần D), [sensor_catalog.py](hydrogen_gra/sensor_catalog.py) (bản đồ cảm biến), [sensor_scales.py](hydrogen_gra/sensor_scales.py) (thiết lập cho phòng thí nghiệm và pilot) và [scale_comparison.py](hydrogen_gra/scale_comparison.py). Kiểm thử: [tests/test_sensor_design.py](tests/test_sensor_design.py).
