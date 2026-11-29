# Project

## Transcript

```txt
Phương án 1: Định dạng .stl là 2 file A và B
Hình B: hình răng cửa ban đầu, nguyên vẹn(cụ thể R11)
Hình A: hình răng cửa(R11) đã được mài giảm kích thước, giảm các mặt (rìa cắn, mặt ngoài, mặt trong, 2 mặt bên)

Phương án 2: Định dạng .mix, .bin
Là mỹ đã chồng 2 cái hình A B đó vào một hình í, cũng đo các chỉ số như cái bảng kiểm
```

## Hướng dẫn nghiên cứu

### Những gì đã biết về dữ liệu hiện có

- `R1-4, B_UpperJaw.stl`: STL nhị phân do CEREC/inLab sinh ra; đây là mesh **trước / răng còn nguyên**.
- `R1-4, A_UpperJaw.stl`: STL nhị phân do CEREC/inLab sinh ra; đây là mesh **sau / răng đã mài**.
- `R1-4, da shaoe.bin`: datastore `CCB2` của Meshmixer. Header có `R1 Before` và `R1 After`, xác nhận ý nghĩa A/B.
- `R1-11 da shape.mix`: scene Meshmixer 3 chứa cả mesh A và B kèm transform chồng hình.
- A có 728.804 tam giác; B có 744.071 tam giác. Cả hai đều là mô hình toàn hàm trên, không phải răng 11 tách riêng.
- File `.mix` trỏ tới `R1-11, A/B_UpperJaw.stl`, nhưng STL đang có là `R1-4`. Phải ghép đúng cặp ca trước khi đo hoặc train.
- `standard.jpg` là bảng kiểm tiền lâm sàng (tiếng Việt) cho mài cừi răng cửa phục hồi toàn sứ: chuẩn bị mẫu hàm, mài hạ thấp rìa cắn khoảng 2 mm, mài mặt bên 1-1.5 mm, thành hội tụ 10-12°, đường hoàn tất liên tục láng 1-1.5 mm, không có gờ/khấc, bề mặt cừi răng nhẵn và bo tròn. Chấm theo `Tốt / Trung bình / Kém`, kèm điều kiện `Trượt`.

### Phần mềm/nghiên cứu gần nhất

| Phần mềm / nghiên cứu | Chức năng | Liên quan thế nào |
| --- | --- | --- |
| Dentsply Sirona `prepCheck` | So bài mài của sinh viên với bài mài chuẩn của giảng viên. Đo độ sâu mài mặt nhai/mặt bên, độ hội tụ ngoài-trong và gần-xa, vùng lẹm, loại và bề rộng đường hoàn tất, các góc nối; phản hồi bằng màu. | Sản phẩm thương mại gần nhất; STL ở đây cũng ra từ CEREC/inLab. Đóng, phải dùng hệ sinh thái Sirona. |
| KaVo `Dental Teacher`, Planmeca `Compare`, E4D `Compare` | Các hệ so sánh/phản hồi bài mài kỹ thuật số; E4D Compare có cả kỹ thuật 3D. | Tham khảo tốt cho cách thiết kế UX và cách đặt metric, không mã nguồn mở. |
| Li et al., `J Prosthet Dent`, doi `10.1016/j.prosdent.2023.10.010` | Đánh giá tự động bằng thuật toán hình học cho độ mài mặt nhai và độ hội tụ toàn phần. | Bản thiết kế tốt để làm rule engine tái lập được. |
| `Automatic Evaluation of Crown Preparation Using Image Processing`, [PMC7866943](https://pmc.ncbi.nlm.nih.gov/articles/PMC7866943/) | Đăng ký ảnh trước/sau, tách răng, rồi tính độ mài và góc. Công bố MAE góc 7,17° và IoU trung bình 0,89. | Cùng ý tưởng A/B nhưng dùng ảnh thay cho mesh 3D. |
| Alsharif et al., `BDJ Open` 2024, [PMC11618475](https://pmc.ncbi.nlm.nih.gov/articles/PMC11618475/) | Đánh giá `prepCheck` so với bài mài chuẩn trong giảng dạy đại học và ghi rõ những khía cạnh nào được so sánh. | Tài liệu học thuật sát đề tài này nhất. |

### Model và dataset liên quan

- Tách/nhãn răng: **MeshSegNet**, **TSegNet / TSGNet / ToothGroupNetwork**, **PointNet++**, **DGCNN**, **PointTransformer**.
- **3DTeethSeg'22**: 1.800 scan của 900 bệnh nhân kèm nhãn FDI, [arXiv:2305.18277](https://arxiv.org/abs/2305.18277), [code cuộc thi](https://github.com/abenhamadou/3DTeethSeg22_challenge).
- **Teeth3DS+**: benchmark cho phát hiện, tách, gán nhãn và landmark răng, [arXiv:2210.06094](https://arxiv.org/abs/2210.06094).
- **PrepNet**: deep learning hình học đa nhiệm để phát hiện và đánh số răng đã mài trong mô hình scan 3D, [PubMed 42874985](https://pubmed.ncbi.nlm.nih.gov/42874985/).
- Đường hoàn tất / margin line: [phát hiện đường hoàn tất bằng deep learning](https://www.sciencedirect.com/science/article/pii/S0022391323007692) và [tách margin line 3D tự động](https://www.sciencedirect.com/science/article/pii/S0010482525013125).
- Sinh mão: **Tooth3dNet** ([PubMed 41985738](https://pubmed.ncbi.nlm.nih.gov/41985738/)), [ATCD-3DOS-DAPGAN](https://link.springer.com/article/10.1007/s00500-026-11397-6), [sinh đáy mão 3D](https://www.spiedigitallibrary.org/conference-proceedings-of-spie/12931/129310I/3D-generation-of-dental-crown-bottoms-using-context-learning/10.1117/12.3006955.short).
- Chưa có model công khai nào ánh xạ trực tiếp hai file STL toàn hàm sang đúng bảng kiểm `standard.jpg`. Các công trình hiện có chỉ giải từng phần: tách răng, đánh số, dò margin, hoặc sinh mão.

### Pipeline đề xuất

1. **Chuẩn bị dữ liệu**: chuyển STL sang PLY/OBJ bằng `trimesh`, `Open3D` hoặc `pymeshlab`; giảm bớt/remesh; chỉ dùng `.mix/.bin` làm tham chiếu chồng hình.
2. **Đăng ký mesh**: căn B sang A trên vùng không mài (các răng khác, vòm miệng) bằng ICP/CPD/RANSAC.
3. **Cắt ROI**: tách răng FDI 11 hoặc vùng đã mài; giai đoạn đầu làm tay, sau đó dùng model tách răng.
4. **Tính đặc trưng hình học**:
   - Mài hạ thấp rìa cắn: khoảng cách nearest-surface từ B tới A ở rìa cắn; mục tiêu khoảng 2 mm.
   - Mài mặt bên: khoảng cách nearest-surface từ B tới A trên mặt ngoài, mặt trong và hai mặt bên; mục tiêu khoảng 1-1.5 mm.
   - Độ hội tụ/taper: fit mặt phẳng hoặc mặt trụ lên các thành; đo góc so với hướng đặt mão; cần hỏi bác sĩ chuyên khoa phục hình xem 10-12° là tính cho từng thành hay tổng độ hội tụ.
   - Vùng lẹm/khấc: so normal của thành với hướng đặt mão.
   - Đường hoàn tất: dò biên vùng đã mài bằng độ cong hoặc tách vùng; đo độ liên tục, bề rộng, độ láng và độ bo tròn của góc nối.
   - Khoảng hở với răng đối diện và tiếp xúc răng kế cần scan hàm dưới và nhãn răng kế, hiện chưa có.
5. **Chấm điểm**: trước hết làm rule engine giải thích được, ánh xạ đặc trưng mm/độ sang `Tốt / Trung bình / Kém / Trượt`. Sau khi gom đủ ca được chuyên gia gán nhãn, thử `LightGBM`, `XGBoost` hoặc SVM trên vector đặc trưng. Học sâu end-to-end cần dataset gán nhãn lớn hơn nhiều.
6. **Sinh chuẩn mẫu**: offset mesh B còn nguyên thêm 1-1.5 mm với taper 10-12° và đường hoàn tất bo tròn, rồi nhờ bác sĩ chuyên khoa phục hình duyệt. Các model sinh mão/margin là tham khảo tốt nhưng giải bài toán khác.

### Kế hoạch đánh giá

- Đo MAE theo mm và theo độ so với số đo tay của chuyên gia.
- Đo độ đồng thuận giữa người chấm bằng Cohen's kappa hoặc ICC.
- Báo confusion matrix theo từng mục của bảng kiểm, không chỉ tổng điểm.
- So sánh rule-only với rule + ML, mesh gốc với mesh đã đăng ký, toàn hàm với răng đã cắt.
- Xác nhận lại trọng số điểm với bảng kiểm gốc; điểm trên bảng là 0.5, 1.5, 2, 1.5, 1.5, 2, 1.0 (tổng 10.0), và mọi ô `Trung bình` đúng bằng một nửa ô `Tốt`.

## Phần mềm hiện có

Một CLI Python chạy được, nằm trong `src/dental_standards/`.

### Cài đặt môi trường

```bash
uv sync
```

### Chạy

```bash
uv run dental-standards --output report.json
```

Mặc định đọc `data/R1-4, B_UpperJaw.stl` (răng nguyên) và `data/R1-4, A_UpperJaw.stl` (răng đã mài). Muốn phân tích ca khác hoặc tự chỉ định ROI:

```bash
uv run dental-standards \
  --before "data/R1-4, B_UpperJaw.stl" \
  --after "data/R1-4, A_UpperJaw.stl" \
  --roi center \
  --roi-center -6,-31,1.2 \
  --roi-radius-mm 3.5 \
  --detail-radius-mm 6.0 \
  --incisal-axis 0,0,1 \
  --labial-axis 0,-1,0 \
  --output report.json
```

### Chương trình làm gì

1. Đọc file STL nhị phân, không cần thư viện mesh bên ngoài.
2. Đăng ký B sang A bằng centroid+ICP và PCA+ICP, giữ phương án có RMSE thấp hơn.
3. Hàn các đỉnh STL bị lặp thành mesh có chỉ số, để các tam giác dùng chung đỉnh và dùng được topology bề mặt.
4. Dựng trường khoảng cách nearest-surface từ B sang A (theo từng đỉnh) và từ A sang B (theo từng đỉnh).
5. Chọn ROI tự động từ cụm đã mài phía trước, hoặc theo tâm do người dùng nhập.
6. Phân loại mặt rìa cắn, mặt ngoài, mặt trong, mặt gần, mặt xa theo bộ trục cấu hình được.
7. Tính trung vị/phân vị độ mài trên phần đã mài của từng mặt, và taper trên các thành.
8. Dò vòng đường hoàn tất từ biên giữa vùng đã mài và vùng còn nguyên: độ liên tục, bề rộng chamfer, độ gợn, số mảnh, chỗ đứt.
9. Chấm chất lượng bề mặt cừi răng: độ nhẵn, mật độ gờ/khấc, độ sắc của góc bo.
10. Ánh xạ mọi số đo sang `Tốt / Trung bình / Kém / Trượt / Không đánh giá được`, quy ra điểm và ghi report.

### Các tùy chọn chính

| Tùy chọn | Ý nghĩa |
| --- | --- |
| `--roi auto\|center` | Tự chọn cụm phía trước, hoặc ROI hình cầu do người dùng nhập. |
| `--roi-strategy anterior\|largest` | Với ROI tự động: chọn cụm lồi ra phía mặt ngoài nhiều nhất, hoặc cụm lớn nhất. |
| `--roi-radius-mm` | Bán kính cầu ROI dùng để tính độ mài (mặc định `3.5`). |
| `--detail-radius-mm` | Bán kính cầu dùng cho đường hoàn tất và bề mặt cừi răng (mặc định `6.0`); phải chứa trọn cừi răng. |
| `--prepared-threshold-mm` | Độ sâu được coi là "đã lấy vật liệu" (mặc định `0.3`). Tăng lên khi hai scan lệch hệ thống. |
| `--roi-min-distance-mm`, `--roi-max-distance-mm` | Khoảng cách dùng để tìm các mặt đã mài. |
| `--roi-cluster-radius-mm` | Bán kính nối các mặt đã mài thành cụm. |
| `--incisal-axis`, `--labial-axis` | Hệ trục của răng; mặc định giả định rìa cắn `+Z`, mặt ngoài `-Y`. |
| `--sample-points`, `--target-points` | Số điểm lấy mẫu cho ICP. Truy vấn khoảng cách luôn dùng tối thiểu 200k tâm tam giác. |
| `--icp-iterations`, `--max-correspondence-mm` | Tham số điều khiển đăng ký. |
| `--no-register` | Bỏ qua đăng ký khi hai STL vốn đã cùng hệ tọa độ. |

### Kết quả xuất ra

`report.json` chứa `inputs`, `registration`, `roi`, `axes`, đặc trưng từng mặt, số đo đường hoàn tất, số đo bề mặt cừi răng, và khối `scoring` kèm điểm từng tiêu chí. Tiêu chí duy nhất còn phải chấm tay là `Chuan bi mau ham` (mục 1); các mục còn lại đều tính tự động.

CLI cũng in bảng điểm ra terminal, nên không cần mở JSON vẫn thấy kết quả cuối:

```txt
   tieu chi                diem trang thai                dat
 1 Chuan bi mau ham        0.50 khong_danh_gia_duoc         -
 2 Mai ha thap ria can     1.50 kem                      0.00
 3 Mai mat ngoai           2.00 kem                      0.00
 4 Mai mat trong           1.50 kem                      0.00
 5 Mai mot ben             1.50 trung_binh               0.75
 6 Duong hoan tat          2.00 tot                      2.00
 7 Be mat cui rang         1.00 tot                      1.00
   TONG                   10.00                          3.75
score: 3.75 / 10.0 (37.5%), auto-evaluated 9.5, manual 0.5
verdict: kem
```

### Kiểm tra chất lượng

```bash
uv run pytest -q
uv run ruff check .
uv run ty check src
```

## Giải thích report

Phần này giải thích file `report.json` sinh ra bởi:

```bash
uv run dental-standards --output report.json
```

File JSON gồm 6 nhóm chính: `inputs`, `registration`, `roi`, `axes`, `features`, `scoring`.

### 1. `inputs`

```json
{
  "before": "data/R1-4, B_UpperJaw.stl",
  "after": "data/R1-4, A_UpperJaw.stl"
}
```

- `before`: mesh răng nguyên vẹn, dùng làm mốc so sánh.
- `after`: mesh răng đã mài, cần được đánh giá.
- Đúng với quy ước trong README: `B = before`, `A = after`.

### 2. `registration`

```json
{
  "method": "centroid+icp",
  "rmse_mm": 0.1339,
  "iterations": 25,
  "translation_mm": [-2.126, 2.613, 0.501]
}
```

- `method`: chương trình thử `centroid+icp` và `pca+icp`, giữ phương án có `rmse_mm` nhỏ hơn.
- `rotation`: ma trận xoay 3x3 áp dụng cho `before`.
- `rmse_mm`: sai số căn chỉnh trung bình. `0.134 mm` là mức chấp nhận được cho scan trong miệng.
- Nếu `rmse_mm` lớn (xấp xỉ 0.3 mm trở lên), mọi số reduction bên dưới đều không đáng tin.

### 3. `roi`

```json
{
  "method": "auto:anterior",
  "center_mm": [-5.2857, -29.7033, 4.5797],
  "radius_mm": 3.5,
  "detail_radius_mm": 6.0,
  "points": 1938,
  "prepared_points": 1511,
  "prepared_cluster_points": 8527
}
```

- `center_mm`: tâm vùng phân tích, nằm trên bề mặt răng đã mài (phía labial), không phải tâm trục răng.
- `radius_mm`: bán kính ROI dùng cho reduction/taper.
- `detail_radius_mm`: bán kính vùng dùng cho đường hoàn tất và bề mặt cừi răng. Phải đủ lớn để chứa trọn cừi răng.
- `points` / `prepared_points`: số đỉnh mesh trong ROI và số đỉnh được coi là đã mài.
- `prepared_cluster_points`: số đỉnh của cụm mài lớn nhất trước khi cắt theo bán kính.

### 4. `axes`

```json
{
  "incisal": [0, 0, 1],
  "labial": [0, -1, 0],
  "mesial": [-1, 0, 0]
}
```

- `incisal`: hướng từ cổ răng về rìa cắn, cũng là hướng đặt mão.
- `labial`: hướng mặt ngoài.
- `mesial`: suy ra từ hai trục trên, không tự động theo nghĩa FDI.

Ba trục quyết định việc gán mặt và dấu của taper. Với bộ scan hiện tại, phần lớn normal hướng `-Z`, tức mô hình được scan từ phía mặt nhai; nếu kết quả `incisal`/`lingual` có vẻ ngược, thử `--incisal-axis 0,0,-1`.

### 5. `features.reduction` (mục 2-5 bảng kiểm)

Với mỗi mặt, chỉ tính trên phần đã mài:

- `count`: số đỉnh thuộc mặt đó và có reduction ≥ `--prepared-threshold-mm`.
- `median_mm`: giá trị chính dùng để chấm điểm, là khoảng cách nearest-surface từ B tới A.
- `p75_mm`, `p95_mm`: kiểm tra outlier và độ không đồng đều.

Giá trị hiện tại:

| Mặt | `median_mm` | Ý nghĩa nhanh |
| --- | ---: | --- |
| `incisal` | 2.84 mm | Cao hơn mục tiêu khoảng 2 mm. |
| `labial` | 2.13 mm | Cao hơn khoảng 1-1.5 mm. |
| `lingual` | 0.40 mm | Thấp hơn nhiều so với 1-1.5 mm. |
| `mesial` | 1.40 mm | Trong khoảng 1-1.5 mm. |
| `distal` | 1.75 mm | Hơi cao hơn khoảng 1-1.5 mm. |

Lưu ý: nearest-surface distance là proxy. Nó cộng dồn sai số căn chỉnh, nhiễu scan và hình giải phẫu.

### 6. `features.taper` (mục 3-5 bảng kiểm)

- `*_taper_deg`: độ nghiêng của thành so với trục insertion, đo bằng mặt phẳng fit trên thành đó.
- `*_plane_residual_mm`: độ lệch trung bình của đám điểm so với mặt phẳng vừa fit.
- Nếu `*_plane_residual_mm > 0.25 mm`, thành không còn là mặt phẳng (thành cong, hoặc đám điểm lẫn nhiều hình giải phẫu) nên `*_taper_deg` **không được xuất ra** thay vì xuất một số vô nghĩa.
- `mesial_distal_convergence_deg`: tổng taper của hai thành mesial và distal.

Trong report hiện tại, cả ba thành đều bị loại vì residual 0.37-0.72 mm, nên mục 3-5 chỉ còn chấm theo reduction. Đây là điểm cần cải tiến: fit cylinder/đường sinh thay vì fit plane.

### 7. `features.finish_line` (mục 6 bảng kiểm)

Đây là đường mũi tên trắng trong bảng kiểm: đường bao quanh răng, nơi cừi răng đã mài gặp phần răng còn nguyên.

Cách đo:

1. Lấy mesh B đã đăng ký, gắn cờ "đã mài" cho từng mặt tam giác khi reduction ≥ ngưỡng, rồi làm mượt cờ này trên lân cận để bỏ nhiễu lấm tấm.
2. Biên giữa vùng đã mài và vùng còn nguyên chính là đường hoàn tất; các cạnh biên được nối thành vòng.
3. Chọn mảnh biên "giống vòng" nhất: phủ nhiều cung nhất mà ít lệch chiều cao nhất.
4. Chia 72 cung 5° quanh trục răng và đo các chỉ số dưới đây.
5. Bề rộng được đo bằng khoảng cách **trên bề mặt** (geodesic) từ mép ngoài của đường hoàn tất tới chỗ reduction đạt 90% độ sâu thành, tức là bề rộng của bevel/chamfer.

```json
{
  "continuity": 0.958,
  "covered_bins": 69,
  "total_bins": 72,
  "fragments": 1,
  "max_gap_mm": 0.207,
  "waviness_mm": 0.207,
  "height_waviness_mm": 0.064,
  "radius_waviness_mm": 0.207,
  "height_range_mm": 2.263,
  "ring_radius_mm": 2.374,
  "ring_center_mm": [-5.756, -27.116, 3.704],
  "ring_length_mm": 36.909,
  "prepared_threshold_mm": 0.3,
  "boundary_points": 186,
  "width_bins": 59,
  "width_mm": 1.094,
  "width_p25_mm": 0.76,
  "width_p75_mm": 2.246
}
```

| Khóa | Ý nghĩa |
| --- | --- |
| `continuity` | Tỉ lệ chu vi quanh răng có đường hoàn tất. `1.0` là liên tục kín. |
| `covered_bins` / `total_bins` | Số cung 5° có đường hoàn tất trên tổng số cung. |
| `fragments` | Số mảnh đường hoàn tất đủ lớn. Nhiều mảnh nghĩa là đường bị đứt. |
| `max_gap_mm` | Cung thiếu dài nhất, quy ra mm theo bán kính vòng. |
| `waviness_mm` | Độ gợn của đường, lấy giá trị lớn hơn giữa gợn theo chiều cao và gợn theo bán kính. |
| `height_range_mm` | Chênh lệch chiều cao giữa các cung; đường hoàn tất lý tưởng nằm gần một mặt phẳng nên số này nhỏ. |
| `ring_radius_mm`, `ring_center_mm` | Bán kính và tâm trục của vòng, dùng để đối chiếu lại trên MeshLab. |
| `ring_length_mm` | Tổng chiều dài polyline của vòng. So với `2πr` để biết đường có bị răng cưa không. |
| `width_mm` | Bề rộng đường hoàn tất, mục tiêu 1-1.5 mm theo bảng kiểm. |
| `width_p25_mm`, `width_p75_mm` | Phân vị bề rộng, cho biết đường có đều hay không. |

Chấm điểm mục 6:

- `trượt`: `boundary_points < 30` hoặc `continuity < 0.5`, tức không phân biệt rõ được đường hoàn tất - đúng cột `Trượt` của bảng kiểm.
- `tốt`: `continuity ≥ 0.95`, `width` trong 1-1.5 mm, `waviness ≤ 0.35 mm`.
- `trung bình`: `continuity ≥ 0.75`, `width` trong 0.7-2.0 mm, `waviness ≤ 0.8 mm`.
- `kém`: còn lại.

Với ca R1-4: đường hoàn tất kín 96% chu vi, 1 mảnh, bề rộng 1.09 mm → `tot`.

### 8. `features.prepared_surface` (mục 7 bảng kiểm)

Đây là phần chấm hình dạng cừi răng đã mài: nhẵn/láng, có khấc hay không, các góc bo có tròn đều không.

Cách đo, chỉ trên các đỉnh của mesh A có reduction ≥ ngưỡng:

1. Với mỗi đỉnh, lấy 16 lân cận gần nhất và fit một mặt phẳng cục bộ.
2. `roughness_um`: trung vị khoảng lệch của các điểm so với mặt phẳng đó, đổi ra µm. Đây là "nhẵn/láng".
3. `residual_p95_um`: phân vị 95 của cùng đại lượng, bắt các chỗ lồi lõm cục bộ.
4. `crease_fraction`: tỉ lệ đỉnh có normal lệch > 40° so với lân cận, tức có gờ gãy/khấc.
5. `sharpness_deg`: phân vị 95 của góc lệch normal; càng lớn thì góc bo càng sắc, không tròn đều.

```json
{
  "points": 5673,
  "roughness_um": 9.8,
  "residual_p95_um": 19.4,
  "crease_fraction": 0.0,
  "sharpness_deg": 6.4,
  "sharpness_p99_deg": 9.8
}
```

Chấm điểm mục 7:

- `trượt`: `crease_fraction > 0.02` hoặc `residual_p95_um > 400`, tức có khấc rõ, tương ứng cột `Trượt`.
- `tốt`: roughness ≤ 50 µm, crease ≤ 0.2‰, sharpness ≤ 20°, residual_p95 ≤ 120 µm.
- `trung bình`: roughness ≤ 120 µm, crease ≤ 1%, sharpness ≤ 35°.
- `kém`: còn lại.

Với ca R1-4: bề mặt rất nhẵn (9.8 µm), không có khấc, góc bo 6.4° → `tot`.

### 9. `scoring`

Mỗi phần tử trong `criteria` gồm:

- `key`, `label`: tên tiêu chí và tên tương ứng bảng kiểm.
- `weight`: điểm tối đa của tiêu chí, lấy đúng theo cột `Tốt`.
- `status`: `tot`, `trung_binh`, `kem`, `truot`, `khong_danh_gia_duoc`.
- `points`: điểm đạt được của tiêu chí.
- `value`, `reason`: số đo và logic chấm.

Cách quy ra điểm, khớp với ba cột `Tốt / Trung bình / Kém` của bảng kiểm:

| `status` | Hệ số | Ví dụ mục 3 (2 điểm) |
| --- | ---: | ---: |
| `tot` | 1.0 | 2.0 |
| `trung_binh` | 0.5 | 1.0 |
| `kem` | 0.0 | 0.0 |
| `truot` | 0.0 | 0.0 |
| `khong_danh_gia_duoc` | không tính | - |

Tổng điểm tối đa = 10.0, đúng bằng tổng cột `Tốt` của bảng kiểm: 0.5 + 1.5 + 2 + 1.5 + 1.5 + 2 + 1.

Report hiện tại:

```json
{
  "score": 3.75,
  "evaluated_weight": 9.5,
  "total_weight": 10.0,
  "manual_weight": 0.5,
  "normalized_score": 0.395,
  "percent": 37.5,
  "verdict": "kem"
}
```

| Mục | Trọng số | Trạng thái | Điểm |
| --- | ---: | --- | ---: |
| 1. Chuẩn bị mẫu hàm | 0.5 | không đánh giá được (cần người) | - |
| 2. Mài hạ thấp rìa cắn | 1.5 | kém (2.84 mm) | 0.00 |
| 3. Mài mặt ngoài | 2.0 | kém (2.13 mm) | 0.00 |
| 4. Mài mặt trong | 1.5 | kém (0.40 mm) | 0.00 |
| 5. Mài mặt bên | 1.5 | trung bình | 0.75 |
| 6. Đường hoàn tất | 2.0 | tốt | 2.00 |
| 7. Bề mặt cừi răng | 1.0 | tốt | 1.00 |
| **Tổng** | **10.0** | | **3.75 / 10.0 (37.5%)** |

- `score`: tổng điểm tự động.
- `evaluated_weight`: điểm tối đa của các mục chấm tự động (9.5).
- `manual_weight`: điểm của mục còn phải chấm tay (0.5).
- `normalized_score`: `score / evaluated_weight`.
- `percent`: `score / total_weight`, tức điểm cuối cùng trên thang 10.
- `verdict`: `truot` nếu có bất kỳ mục nào `truot`; ngược lại `tot` khi đạt ≥ 90% điểm tự động, `trung_binh` khi ≥ 60%, còn lại `kem`.

### Cách đọc report này trong research

1. Kiểm tra `registration.rmse_mm`: nếu lớn, sửa căn chỉnh trước khi tin vào metric.
2. Kiểm tra `axes`: đổi `--incisal-axis` nếu mặt `incisal`/`lingual` bị hoán đổi.
3. Mở A/B trong Meshmixer hoặc MeshLab, so `roi.center_mm`, `finish_line.ring_center_mm` và `ring_radius_mm` với vị trí đường hoàn tất thật.
4. Nhờ bác sĩ xác nhận ngưỡng reduction, taper và định nghĩa bề rộng đường hoàn tất.
5. Sau khi có vài chục ca được giảng viên chấm, thay rule engine bằng mô hình phân loại trên các đặc trưng trong `features`.

## Hạn chế đã biết

Những chỗ chưa đủ tin cậy, cần biết trước khi dùng điểm số:

- Mới có một ca (`R1-4`). Toàn bộ ngưỡng (`Tốt / Trung bình / Kém`) là tạm thời và chưa hiệu chuẩn với giảng viên.
- Hai file STL là scan mẫu thạch cao, có sai lệch hệ thống giữa A và B. Ngưỡng `0.3 mm` cho "đã mài" vì thế có thể cắt lẹm hoặc lấn sang vùng chưa mài; hãy thử `--prepared-threshold-mm` khác nhau và xem `continuity` thay đổi ra sao.
- Taper đang fit bằng mặt phẳng, nên bị loại khi thành cong (residual > 0.25 mm). Cần thay bằng fit trụ/đường sinh để chấm được mục 3-5 đầy đủ.
- Mục 2 (`mài hở so với răng đối diện`) và mục 5 (`còn tiếp xúc răng kế`) cần scan hàm đối diện và nhãn răng kế, hiện chưa có.
- Mục 6 với ca này cho `tot` (kín 96%, rộng 1.09 mm) nhưng vòng được dò tự động trên mesh B; cần một người đối chiếu `ring_center_mm` trên phần mềm 3D trước khi tin.
- Mục 1 (`chuẩn bị mẫu hàm`) vẫn phải chấm tay, chiếm 0.5 điểm.
- Taper chưa chấm được cho ca này nên mục 3-5 chỉ dựa trên độ mài; một ca mài đúng độ sâu nhưng thành phân kỳ vẫn có thể bị chấm cao hơn thực tế.

## Cải thiện

Thứ tự dưới đây xếp theo mức tăng độ tin cậy của điểm số, không theo mức độ dễ làm.

### 1. Dữ liệu (quan trọng nhất, quyết định phần lớn kết quả)

Thêm STL là đúng hướng, nhưng phải là **cặp A/B đúng ca kèm phiếu điểm của giảng viên**. Thêm nhiều file A mà không có B và không có nhãn thì không dùng được.

| Cần | Tối thiểu | Dùng để làm gì |
| --- | ---: | --- |
| Cặp A/B **đúng ca** | 20-30 ca | Hiệu chuẩn ngưỡng `Tốt / Trung bình / Kém`. Hiện chỉ có 1 ca nên mọi ngưỡng vẫn là tạm thời |
| Nhãn **từng mục 1-7** do giảng viên chấm | cùng 20-30 ca | Đo accuracy theo từng mục, không chỉ tổng điểm; biết rule nào sai |
| Số đo tay (mm) trên một số ca | 5-10 ca | Kiểm tra MAE của reduction và bề rộng đường hoàn tất - đây mới là ground truth thật |
| Hàm đối diện + nhãn răng kế | 5 ca | Mục 2 (`mài hở >2.5 mm`) và mục 5 (`còn tiếp xúc răng kế`) hiện **không thể** chấm |
| Scan hàm dưới / tương quan khớp cắn | 5 ca | Đo khoảng hở với răng đối diện |

Ba vấn đề dữ liệu của ca R1-4 cần xử lý trước khi tin bất kỳ con số nào:

- A và B được scan riêng nên lệch hệ thống khoảng `0.3 mm`, làm ngưỡng "đã mài" rất nhạy.
- Răng nằm ở rìa labial của mẫu đã trim, nên phần ngoài của đường hoàn tất có thể đã bị cắt mất và `continuity` bị đánh giá thấp oan.
- `.mix`/`.bin` trỏ tới `R1-11` còn STL là `R1-4`, phải ghép đúng cặp trước khi đo.

### 2. Thuật toán

1. **Tách răng và dựng hệ trục riêng của răng** - tác động lớn nhất. Hiện `incisal`/`labial` là hằng số truyền tay và tâm ROI nằm trên mặt labial chứ không phải trục răng. Dùng `TSegNet`/`3DTeethSeg` hoặc tách vùng thô rồi PCA để lấy trục dài và mặt phẳng cổ răng. Không có bước này thì mục 3-7 đều có thể lệch.
2. **Taper bằng fit trụ/đường sinh** thay vì fit mặt phẳng. Hiện cả ba thành đều bị loại vì residual 0.37-0.72 mm, nên mục 3-5 chỉ còn chấm theo độ mài.
3. **Phát hiện vùng lẹm (undercut)**: chiếu theo hướng đặt mão, tìm chỗ bán kính tăng dần về phía rìa cắn. Đây là cột `Trượt` của mục 3-5, hiện chưa có.
4. **Đăng ký loại trừ vùng đã mài**: ICP hiện dùng cả răng đã mài nên transform bị kéo về phía vùng thay đổi; chỉ nên fit trên vùng không đổi (răng kế, vòm miệng).
5. **Kiểm chứng bề rộng đường hoàn tất** bằng đo thực (kẹp côn hoặc micro-CT) trên 5 ca, để biết khoảng cách geodesic đang lệch bao nhiêu mm.

### 3. Hiệu chuẩn và ML

- 20-30 ca có nhãn: chỉ cần **chỉnh ngưỡng** cộng `LogisticRegression` trên khoảng 15 đặc trưng đã có. Chưa cần deep learning.
- 100+ ca mới nên thử `LightGBM` hoặc XGBoost.
- Học sâu end-to-end (ảnh/mesh sang điểm) cần hàng nghìn ca, ngoài phạm vi hiện tại.
- Bắt buộc báo **confusion matrix theo từng mục** và **Cohen's kappa** giữa hai giảng viên; không có hai thứ này thì không ai tin con số tổng.

### 4. Hiển thị

Report hiện chỉ có số. Hai thứ rẻ mà tăng độ tin cậy nhiều:

- Ảnh **heatmap độ mài** (xanh sang đỏ) chồng trên mesh, giống cách `prepCheck` phản hồi.
- Ảnh **vòng đường hoàn tất** tô màu, kèm `ring_center_mm` và `ring_radius_mm` đã có sẵn để mở lại bằng MeshLab đối chiếu.

Nếu chưa muốn viết nhiều code: xuất thêm file `.ply` có màu theo đỉnh để mở trực tiếp bằng MeshLab, chỉ khoảng 20 dòng.

### 5. Thứ tự làm đề xuất

1. Xin 20-30 cặp A/B kèm phiếu điểm đã chấm (làm song song, không cần code).
2. Tách răng và dựng trục răng tự động.
3. Taper fit trụ và phát hiện undercut.
4. Đăng ký loại trừ vùng đã mài.
5. Xuất heatmap/PLY để giảng viên đối chiếu.
6. Hiệu chuẩn ngưỡng trên bộ nhãn, rồi mới công bố điểm.

Một câu hỏi cần trả lời trước khi tinh chỉnh: ca `R1-4` được giảng viên chấm thực tế bao nhiêu điểm? Nếu thầy cô chấm 7-8/10 mà tool ra 3.75 thì sai số nằm ở reduction/lingual (do trục răng), không phải ở mục 6-7 (đang ra `tot`).
