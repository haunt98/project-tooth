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
- Xác nhận lại trọng số điểm với bảng kiểm gốc; điểm trên bảng là 0.5, 1.5, 2, 1.5, 1.5, 2, 1.0. Bộ chấm trong repo đã bỏ mục 7 (`Bề mặt cừi răng`, 1.0 điểm) nên tổng còn 9.0 (0.5 + 1.5 + 2 + 1.5 + 1.5 + 2), và mọi ô `Trung bình` đúng bằng một nửa ô `Tốt`.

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

### Chạy bằng Docker

`Dockerfile` dựng sẵn web server (`dental-web`) trên `python:3.12-slim`, cài `uv`, cài dependency theo `uv.lock` bằng `uv sync --frozen --no-dev`, chạy bằng user không phải root, có `HEALTHCHECK` gọi `/health`, mặc định nghe `0.0.0.0:8000` trong container.

```bash
docker build -t dental-standards .
# chỉ mở cổng ra localhost; upload STL vẫn dùng được
docker run --rm -p 127.0.0.1:8000:8000 dental-standards
# nếu muốn có sẵn các ca trong dropdown thì mount thêm thư mục STL
docker run --rm -p 127.0.0.1:8000:8000 \
  -v "$PWD/stl:/app/stl:ro" -v "$PWD/data:/app/data:ro" dental-standards
```

Một lượt phân tích tốn ~8 s CPU và ~870 MB RAM, nên khi chạy production nên đặt sau reverse proxy (Caddy/Nginx, `client_max_body_size` ≥ 320 MB, timeout ≥ 180 s), giới hạn bộ nhớ container (`--memory=2g`) và không publish cổng ra ngoài internet.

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
10. Đo góc thuôn từng thành theo từng cung (radial taper), độ rõ của hai bình diện, góc mặt vát rìa cắn, độ mài nửa mặt trên/nửa mặt dưới, và loại đường hoàn tất (`chamfer`/`shoulder`).
11. Chồng B/A trên bề mặt hai răng kế cận (cửa sổ gần/xa) để phát hiện vết xước, rãnh, khuyết mô do mài lan sang răng bên.
12. Chấm theo bảng tiêu chí đánh giá mới (thang 20 điểm, trừ điểm theo lỗi) kèm lời khuyên luyện tập trong `report.json` → khối `rubric`.
13. Ánh xạ mọi số đo sang `Tốt / Trung bình / Kém / Trượt / Không đánh giá được` cho bảng kiểm cũ (`scoring`), quy ra điểm và ghi report.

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

`report.json` chứa `inputs`, `registration`, `roi`, `axes`, đặc trưng từng mặt, số đo đường hoàn tất, số đo bề mặt cừi răng, khối `scoring` (bảng kiểm cũ, 9 điểm - đã bỏ mục 7) và khối `rubric` (bảng tiêu chí mới, 20 điểm kèm lời khuyên). Ở bảng kiểm cũ, tiêu chí duy nhất còn phải chấm tay là `Chuan bi mau ham` (mục 1).

CLI in cả hai bảng ra terminal:

```txt
report: report.json
   tieu chi                               xep loai                  diem
 1 Hình thể và độ mài giảm kích thước     Không đạt                0.0/4
 2 Độ thuôn                               Tốt                      3.0/3
 3 Các góc chuyển tiếp                    Tốt                      3.0/3
 4 Đường hoàn tất                         Khá                      2.0/4
 5 Độ mịn của bề mặt phục hình            Tốt                      3.0/3
 6 Độ nguyên vẹn của mô răng liền kề      Không đánh giá được          -
rubric: 11.0 / 17.0 diem da cham (toi da 20.0), 64.7%, xep loai trung_binh

   tieu chi                diem trang thai                dat
 1 Chuan bi mau ham        0.50 khong_danh_gia_duoc         -
 2 Mai ha thap ria can     1.50 kem                      0.00
 3 Mai mat ngoai           2.00 kem                      0.00
 4 Mai mat trong           1.50 kem                      0.00
 5 Mai mot ben             1.50 trung_binh               0.75
 6 Duong hoan tat          2.00 tot                      2.00
   TONG                    9.00                          2.75
checklist: 2.75 / 9.0 (30.6%), auto-evaluated 8.5, manual 0.5, verdict kem
```

### Kiểm tra chất lượng

```bash
uv run pytest -q
uv run ruff check .
uv run ty check src
```

## Website chấm điểm cùi răng

Một web server nhỏ chạy bằng thư viện chuẩn Python (không thêm dependency) để nhập dữ liệu và xem kết quả kèm lời khuyên.

### Chạy

```bash
uv run python -m dental_standards.web
# hoặc, sau khi uv sync với mạng để nhận script mới:
uv run dental-web
```

Mở `http://127.0.0.1:8000`.

- `--host`, `--port`: địa chỉ và cổng (mặc định `127.0.0.1:8000`).
- `--cases-dir`: thư mục chứa cặp STL, lặp lại được; mặc định quét `stl/` và `data/`. File được ghép cặp theo tên `R1-4,B_UpperJaw.stl` và `R1-4,A_UpperJaw.stl` (chấp nhận có hoặc không có khoảng trắng sau dấu phẩy).

### Nhập gì

- **Chọn ca có sẵn**: các cặp STL tìm thấy trong `stl/` và `data/` (hiện có R1-1, R1-2, R1-4, R1-5, R1-7).
- **Tải file STL lên**: chọn 2 file, răng nguyên (B) và răng đã mài (A). File được lưu tạm, phân tích xong thì xóa.
- **Tùy chọn nâng cao**: trục rìa cắn, trục mặt ngoài, bán kính ROI, bán kính vùng chi tiết, ngưỡng đã mài (cùng ý nghĩa với cờ CLI).

### Ra gì

1. Điểm tổng theo thang 20 (điểm đã chấm / điểm tối đa đã chấm), phần trăm và xếp loại; cảnh báo khi có mục không chấm được.
2. Thẻ từng tiêu chí: xếp loại, điểm, các lỗi bị trừ kèm số liệu, ghi chú và số đo chính.
3. **Lời khuyên**: danh sách lời khuyên tiếng Việt theo mức (Gợi ý chung / Cần chú ý / Cần sửa) và tiêu chí tương ứng.
4. Bảng số đo chi tiết (độ mài từng mặt, góc thuôn, đường hoàn tất, bề mặt cừi răng, vùng phân tích) và JSON đầy đủ.

### API cho script

- `GET /api/cases`: danh sách cặp ca có sẵn.
- `POST /api/upload?role=before|after[&session=...]`, body là byte file `.stl`: trả về `session`.
- `POST /api/analyze`, JSON `{"case": "R1-4", "options": {...}}` để chạy ca có sẵn hoặc `{"session": "...", "options": {...}}` để chạy file vừa tải lên. Trả về toàn bộ report (gồm `scoring` và `rubric`); lỗi trả `{"error": "..."}` với HTTP 400/413/500.

## Tiêu chí đánh giá mới (thang 20 điểm)

Khối `rubric` trong report và trang web dùng bảng tiêu chí mới gồm 6 mục, tổng tối đa 20 điểm:

| Mục | Tối đa | Tốt | Khá | Trung bình | Không đạt |
| --- | ---: | --- | --- | --- | --- |
| Hình thể và độ mài giảm kích thước | 4 | 3-4 | 2 | 1 | 0 |
| Độ thuôn | 3 | 3 | 2 | 1 | 0 |
| Các góc chuyển tiếp | 3 | 3 | 2 | 1 | 0 |
| Đường hoàn tất | 4 | 3-4 | 2 | 1 | 0 |
| Độ mịn của bề mặt phục hình | 3 | 3 | 2 | 1 | 0 |
| Độ nguyên vẹn của mô răng liền kề | 3 | 3 | 2 | 1 | 0 |

Cách quy điểm: bắt đầu từ điểm tối đa của mục, mỗi nhóm lỗi bị vi phạm trừ đúng số điểm của mức vi phạm nặng nhất trong nhóm, cộng dồn các nhóm lỗi rồi kẹp về 0. Nếu dữ liệu không đủ tin cậy để kết luận thì mục đó trả `khong_danh_gia_duoc`, không tính vào tổng; điểm tổng ghi `score / evaluated_max_points`. Xếp loại chung theo tỷ lệ điểm đã chấm: ≥ 85% Tốt, ≥ 65% Khá, ≥ 45% Trung bình, còn lại Không đạt.

### Tiêu chí 1 - Hình thể và độ mài giảm kích thước (4 điểm)

Cùi răng cần giữ được hình thể tương đồng với hình thể giải phẫu ban đầu, đặc biệt ở mặt nhai cần có các mặt phẳng nghiêng theo múi và rãnh giải phẫu thay vì mài mặt phẳng ngang. Đối với răng cửa hàm trên:

- **Mặt ngoài**: đủ 2 bình diện (phía cổ răng song song với trục dài của răng và phía mặt cắn hơi nghiêng trong), độ giảm 1-1,5 mm.
- **Mặt trong**: đủ 2 bình diện (một từ cingulum đến mặt cắn dạng mặt cong lõm, một từ cingulum đến cổ răng dạng mặt cong lồi), đảm bảo còn gờ bên, độ giảm 1-1,5 mm.
- **Mặt bên** (gần/xa): độ giảm 1-1,5 mm.
- **Rìa cắn** (mặt cắn): mặt vát nghiêng trong, độ giảm 1,5-2 mm.
- **Không có vùng lẹm** ở các mặt răng. Vùng lẹm là các vùng lõm hoặc vùng cản trở làm đường lắp không thuận lợi hoặc khiến phục hình không thể xuống sát hoàn toàn vào đường hoàn tất; vùng lẹm làm tăng khe hở bờ, giảm độ khít sát và cản trở quá trình thử/gắn phục hình.

Điểm tối đa 4; cứ vi phạm 1 tiêu chí nhỏ dưới thì trừ theo số điểm tương ứng đến khi về 0:

| Trừ | Điều kiện |
| ---: | --- |
| 1 | Độ giảm kích thước ở các mặt trừ mặt cắn: 0,7 mm đến < 1 mm hoặc > 1,5 mm đến 1,8 mm; ở mặt cắn: 1,2 mm đến < 1,5 mm hoặc > 2 mm đến 2,3 mm |
| 1 | Các mặt bình diện, mặt vát có đủ nhưng không rõ: trong 1 mặt mà 2 bình diện gần như nằm cùng 1 mặt phẳng; hoặc mặt vát của rìa cắn nghiêng trong không rõ, gần như nằm ngang vuông góc với trục dọc của răng; hoặc mặt trong có bình diện gần mặt cắn bị phẳng về phía gần 2 mặt bên vì đã mài mất gờ bên hoàn toàn |
| 2 | Độ giảm kích thước ở các mặt trừ mặt cắn: 0,5 mm đến < 0,7 mm hoặc > 1,8 mm đến 2 mm; ở mặt cắn: 1 mm đến < 1,2 mm hoặc > 2,3 mm đến 2,5 mm |
| 2 | Không có các mặt bình diện rõ ràng: không xuất hiện các mặt bình diện và mỗi mặt răng là một mặt phẳng ngang; mặt cắn không có mặt vát, hoàn toàn vuông góc với trục dọc của răng; mặt vát của mặt cắn bị nghiêng ngoài; hoặc mặt cắn tạo thành 1 góc nhọn bởi mặt ngoài và mặt trong |
| 3 | Độ giảm kích thước ở các mặt trừ mặt cắn: < 0,5 mm hoặc > 2 mm; ở mặt cắn: < 1 mm hoặc > 2,5 mm |

**Lời khuyên**

Khi độ giảm kích thước nằm ngoài khoảng 1-1,5 mm (các mặt trừ mặt cắn) hoặc 1,5-2 mm (mặt cắn), mọi trường hợp đều hiện câu chung:

> Hãy mài và kiểm soát khoảng cách một cách chậm rãi; trong quá trình thực hiện, nên kiểm tra lặp lại bằng dấu cao su để đảm bảo độ giảm kích thước chính xác.

| Trường hợp | Câu khuyên |
| --- | --- |
| Mặt trừ rìa cắn 0,7 mm đến < 1 mm; rìa cắn 1,2 mm đến < 1,5 mm | Bạn sắp làm đúng rồi, chỉ cần mài thêm một chút nữa nhé. |
| Mặt trừ rìa cắn > 1,5 mm đến 1,8 mm; rìa cắn > 2 mm đến 2,3 mm | Bạn sắp làm đúng rồi, nhưng đang hơi quá tay, nên hãy chú ý kiểm soát ở các lần sau |
| Mặt trừ rìa cắn 0,5 mm đến < 0,7 mm; rìa cắn 1 mm đến < 1,2 mm | Độ giảm kích thước vẫn còn thiếu khá nhiều so với chuẩn, hãy mài thêm có kiểm soát nhé |
| Mặt trừ rìa cắn > 1,8 mm đến 2 mm; rìa cắn > 2,3 mm đến 2,5 mm | Bạn đã mài vượt mức chuẩn khá rõ, hãy giảm tốc độ và kiểm soát lại khoảng cách ở các lần sau. |
| Mặt trừ rìa cắn < 0,5 mm; rìa cắn < 1 mm | Độ giảm kích thước hiện vẫn còn quá ít so với chuẩn; bạn cần mài thêm nhiều hơn và kiểm tra thường xuyên để đạt đúng độ sâu. |
| Mặt trừ rìa cắn > 2 mm; rìa cắn > 2,5 mm | Bạn đã mài vượt mức chuẩn khá nhiều; hãy dừng lại rà soát lại thao tác, giảm lực và kiểm soát khoảng cách chặt chẽ hơn ở các lần sau. |

- **Bình diện đủ nhưng không rõ / không có bình diện rõ** (x là độ giảm kích thước mặt ngoài và mặt trong lúc đo):
  - x < 1,5 mm: "Các mặt bình diện có đủ nhưng chưa rõ ranh giới. Bạn hãy nghiêng mũi khoan thêm theo hướng tự nhiên của từng bình diện để làm rõ chúng trên cùng một mặt răng — chỉ mài thêm một chút và luôn kiểm soát khoảng cách cho phép."
  - x ≥ 1,5 mm: "Độ giảm kích thước đã đủ hoặc chạm ngưỡng, nên không mài thêm nữa. Lần sau hãy đặt mũi khoan đúng trục tự nhiên của từng bình diện trước khi mài, quan sát giữa các quãng nghỉ và giữ mũi khoan song song với hướng đã chọn ban đầu."
- **Mặt vát rìa cắn nghiêng trong không rõ** (y là độ giảm kích thước mặt cắn):
  - y < 2 mm: "Vì độ giảm kích thước mặt cắn còn dưới 2 mm, bạn có thể mài vát thêm một chút theo hướng tự nhiên của rìa cắn (nghiêng trong) nhưng vẫn kiểm soát chặt khoảng cách. Lần sau hãy canh góc nghiêng trước khi mài và kiểm tra thường xuyên giữa các quãng nghỉ."
  - y ≥ 2 mm: "Mặt vát của rìa cắn chưa rõ, nhưng độ giảm kích thước mặt cắn đã đạt hoặc vượt ngưỡng 2 mm nên không mài thêm nữa để tránh làm yếu mô răng. Lần sau hãy xác định đúng hướng vát ngay từ đầu, quan sát giữa các quãng nghỉ và giữ mũi khoan ổn định theo trục đã chọn."
- **Mặt trong có bình diện gần mặt cắn bị phẳng về phía 2 mặt bên do đã mài mất gờ bên hoàn toàn**: "Mặt trong có bình diện gần mặt cắn đang bị phẳng về phía hai mặt bên do đã mài mất gờ bên hoàn toàn. Khi dùng mũi khoan quả trám để mài mặt trong, bạn nên thao tác theo cấu trúc giải phẫu ban đầu và không rà mũi khoan ra tới gờ bên để tránh làm hạ gờ bên quá mức. Lần sau hãy dừng lại kiểm tra ranh giới gờ bên thường xuyên hơn và giữ mũi khoan đúng vùng chỉ định."
- **Mặt cắn tạo thành 1 góc nhọn bởi mặt ngoài và mặt trong** (y là độ giảm kích thước mặt cắn): "Mặt cắn đang tạo thành một góc nhọn giữa mặt ngoài và mặt trong, nhưng độ giảm kích thước mặt cắn đã đạt hoặc vượt ngưỡng 2 mm nên không mài giảm thêm nữa; chỉ bo tròn/làm êm nhẹ đỉnh góc nếu cần để tránh làm yếu mô răng. Lần sau hãy định hình mặt vát ngay từ đầu, quan sát giữa các quãng nghỉ và giữ mũi khoan ổn định theo trục đã chọn."

**Trạng thái code**: độ giảm từng mặt, góc 2 bình diện, góc mặt vát rìa cắn đã đo và chấm. Lời khuyên đã chạy cho các dải độ mài, bình diện không rõ và mặt vát rìa cắn. Hai nhánh **mất gờ bên mặt trong** và **mặt cắn tạo góc nhọn** chưa có phép đo nên chưa kích hoạt.

### Tiêu chí 2 - Độ thuôn (3 điểm)

Độ thuôn cùi răng là mức độ hội tụ vào phía mặt nhai của hai thành bên đối diện của cùi răng sau khi sửa soạn. Xác định thông qua góc tạo bởi hai thành trục đối diện, xét trên mặt phẳng cắt dọc theo các hướng khác nhau quanh trục cùi răng:

1. Xác định trục cùi răng dựa trên hình dạng tổng thể và hướng dự kiến lắp phục hình.
2. Xác định các thành trục: mặt ngoài, mặt trong, mặt gần, mặt xa.
3. Tạo các mặt phẳng cắt qua trục cùi răng theo hướng ngoài-trong và gần-xa.
4. Đo góc hội tụ giữa hai thành trục đối diện trên từng mặt phẳng cắt.
5. Kiểm tra lẹm: phát hiện vùng thành bên nghiêng ngược với đường tháo lắp dự kiến.
6. Đánh giá tính đồng đều: so sánh góc thuôn giữa các hướng.

Góc taper mỗi thành (góc giữa thành mỗi mặt của cùi sau mài và trục răng) dao động 3-8°, nghĩa là góc convergence của hai thành đối diện là 6-16° và các thành hội tụ về phía mặt nhai. Điểm tối đa 3:

| Trừ | Điều kiện |
| ---: | --- |
| 1 | Bất kì một góc taper ở mỗi mặt trong khoảng 1 độ đến < 3 độ hoặc > 8 độ đến 10 độ, hoặc 2 thành đối diện song song với nhau |
| 2 | Bất kì một góc taper ở mỗi mặt trong khoảng 0 độ đến < 1 độ hoặc > 10 độ |
| 3 | Góc convergence nằm về phía chân răng, nghĩa là các thành đối diện hướng phân kỳ so với mặt nhai, tạo các vùng lẹm ảnh hưởng nhiều đến phục hình |

**Lời khuyên**

- Bất kì một góc taper ở mỗi mặt 0 đến < 3°: "Thành răng đang tạo với thành trục răng một góc trong khoảng 0 đến dưới 3 độ, chưa đạt độ hội tụ mong muốn. Có thể hiệu chỉnh tối thiểu bằng cách đặt mũi khoan song song để tận dụng độ thuôn vốn có của mũi khoan, tránh nghiêng quá mức; cần đối chiếu định kỳ trong suốt quá trình mài."
- Bất kì một góc taper ở mỗi mặt > 8°, với z là độ giảm kích thước nửa mặt dưới về phía đường hoàn tất của mặt răng đó:
  - z < 1,5 mm: "Thành răng đang tạo với thành trục răng một góc vượt ngưỡng 8 độ; hiện tại mức giảm nửa mặt dưới về phía đường hoàn tất còn dưới 1,5 mm, có thể hiệu chỉnh tối thiểu tại vùng này nhưng phải bảo tồn phần trên gần mặt cắn. Cần kiểm tra định kỳ để kiểm soát độ hội tụ."
  - z ≥ 1,5 mm: "Thành răng đang tạo với thành trục răng một góc vượt ngưỡng 8 độ và mức giảm nửa mặt dưới đã đạt hoặc vượt 1,5 mm; không nên tiếp tục giảm kích thước. Cần đánh giá lại trục mài và đối chiếu sớm hơn ở các lần thực hành sau."
- Góc convergence về phía chân răng (các thành hướng phân kỳ so với mặt nhai), với q là độ giảm kích thước nửa mặt trên về phía mặt cắn của mặt răng đó:
  - q < 1,5 mm: "Xuất hiện vùng lẹm bất lợi cho phục hình. Hiện tại mức giảm nửa mặt trên về phía mặt cắn còn dưới 1,5 mm, có thể hiệu chỉnh tối thiểu nhưng phải bảo tồn nửa mặt dưới; cần kiểm tra định kỳ để kiểm soát độ thuôn."
  - q ≥ 1,5 mm: "Xuất hiện vùng lẹm bất lợi cho phục hình và mức giảm nửa mặt trên đã đạt hoặc vượt 1,5 mm; không nên tiếp tục giảm kích thước. Cần đánh giá lại trục mài và đối chiếu sớm hơn ở các lần thực hành sau."

**Trạng thái code**: đo góc thuôn theo 24 cung quanh trục lấy từ vòng đường hoàn tất, cùng độ mài nửa trên/nửa dưới từng thành; đã chạy đủ 4 nhóm lời khuyên. Có cổng chất lượng: vòng quá nhỏ/đứt hoặc thành cong (residual > 0,8 mm, spread > 12°, |góc| > 40°) thì không chấm.

### Tiêu chí 3 - Các góc chuyển tiếp (3 điểm)

Đánh giá mức độ bo tròn và tính liên tục của các vùng chuyển tiếp giữa hai mặt phẳng hoặc hai bề mặt liền kề trên cùi răng sau sửa soạn:

1. Góc chuyển tiếp giữa các mặt bên (mặt ngoài-gần, ngoài-xa, trong-gần, trong-xa) phải bo tròn nhẹ nhàng, không tạo cạnh sắc hoặc góc nhọn.
2. Góc chuyển tiếp giữa mặt trục và mặt nhai phải chuyển tiếp cong, liên tục, không có cạnh sắc nhọn hoặc chỗ gấp khúc đột ngột.
3. Góc chuyển tiếp tại đường hoàn tất phải liên tục, đường viền cong thoải, rõ ràng, không góc nhọn, khấc hoặc đoạn gấp khúc bất thường.
4. Tính liên tục của bề mặt: không có điểm lồi nhọn, lõm sâu khu trú hoặc biến dạng đột ngột tại vùng chuyển tiếp.

| Trừ | Điều kiện |
| ---: | --- |
| 1 | Một hoặc một số góc chuyển tiếp có bán kính bo chưa đều; còn đường cạnh tương đối rõ nhưng không sắc nhọn; xuất hiện bậc chuyển tiếp nhỏ, khu trú |
| 2 | Nhiều góc chuyển tiếp chưa được bo tròn; xuất hiện các cạnh sắc hoặc góc nhọn rõ rệt tại một số vùng; có bậc nhấp nhô tương đối lớn làm gián đoạn sự liên tục giữa các mặt |
| 3 | Phần lớn các góc chuyển tiếp không được bo tròn; tồn tại nhiều cạnh sắc, góc nhọn hoặc bậc nhấp nhô rõ rệt; hình thể chuyển tiếp giữa các mặt bị gián đoạn nghiêm trọng |

**Lời khuyên**

| Trường hợp | Câu khuyên |
| --- | --- |
| Trừ 1 | Sắp được rùi, hãy dùng mũi khoan mịn bo tròn các góc cạnh thêm một chút nhé |
| Trừ 2 | Cũng tương đối rồi, hãy dùng mũi khoan mịn bo tròn các góc cạnh thêm nữa nhé |
| Trừ 3 | Các góc cạnh chuyển tiếp còn vuông lắm, hãy dùng mũi khoan mịn bo tròn nhiều chút nhé |

**Trạng thái code**: đã chấm mức trừ bằng độ sắc góc (`sharpness_deg`) và tỉ lệ gờ/khấp (`crease_fraction`), và đã dùng đúng 3 câu lời khuyên ở trên theo mức trừ 1/2/3.

### Tiêu chí 4 - Đường hoàn tất (4 điểm)

Đường hoàn tất là một đường cong không gian liên tục, nằm tại vùng chuyển tiếp giữa bề mặt đã sửa soạn và bề mặt răng chưa sửa soạn, bao quanh chu vi cùi răng và xác định giới hạn kết thúc của phần sửa soạn. Đặc điểm:

- Có tính liên tục, tạo thành một đường bao khép kín quanh cùi răng.
- Nằm trên bề mặt mô răng, không phải một đường nằm bên ngoài hoặc bên trong bề mặt.
- Phân định hai vùng: bề mặt cùi răng đã sửa soạn và bề mặt răng chưa sửa soạn.

Thiết kế: `shoulder/chamfer`. Kích thước: chamfer 0,3-0,8 mm; shoulder 0,8-1,2 mm. Vị trí: ngang nướu. Độ liên tục: nhẵn, láng, không có khấc/lẹm.

| Trừ | Điều kiện |
| ---: | --- |
| *Sai thiết kế* | Hình dạng đường hoàn tất không giống hình B hoặc C: không tính các tiêu chí tiếp theo của mục, tính không đạt |
| 1 | Kích thước đường hoàn tất 0,8-1 mm (chamfer) và 1,2-1,5 mm (shoulder); đường hoàn tất trên/dưới nướu 0,5-0,8 mm; đường hoàn tất liên tục có khấc không lẹm |
| 2 | Kích thước 1-1,3 mm (chamfer) và 1,5-1,8 mm (shoulder); trên/dưới nướu 0,8-1 mm; không liên tục có khấc hoặc lẹm |
| 3 | Kích thước 1,3-1,5 mm (chamfer) và 1,8-2 mm (shoulder); trên/dưới nướu 1-1,5 mm; không liên tục có khấc và lẹm |
| 4 | Kích thước trên 1,5 mm; trên/dưới nướu trên 1,5 mm; không liên tục có khấc và lẹm |

**Lời khuyên**

- Hình dạng không giống B/C (chamfer/shoulder), với ac là chiều rộng đường hoàn tất chamfer, as là chiều rộng shoulder:
  - ac < 0,8 mm hoặc as < 1,2 mm: "Đường hoàn tất chưa đúng thiết kế chuẩn (chamfer/shoulder) nhưng còn thiếu độ rộng (chamfer < 0,8 mm hoặc shoulder < 1,2 mm), bạn có thể mài chỉnh thêm nhẹ theo đúng biên dạng chuẩn."
  - ac > 0,8 mm hoặc as > 1,2 mm: "Đường hoàn tất chưa đúng thiết kế chuẩn (chamfer/shoulder) và đã vượt ngưỡng (chamfer > 0,8 mm hoặc shoulder > 1,2 mm), hãy dừng mài thêm, rút kinh nghiệm cho lần sau nhớ kiểm soát lực, không tì mũi khoan vào thành để tránh làm rộng đường hoàn tất."
- Đường hoàn tất ở trên nướu, cách nướu > 0,5 mm: "Đường hoàn tất còn hơi cao, hãy mài thêm nhé, nhưng luôn chú ý kích thước chuẩn"
- Đường hoàn tất không liên tục và/hoặc có khấc: "Đường hoàn tất chưa đạt lắm, bạn hãy rà lại thám trâm và dùng mũi khoan kiểm soát lực nhẹ nhàng để hoàn thiện đường hoàn tất hơn nhé"

**Trạng thái code**: đã dựng vòng, phân loại `chamfer`/`shoulder`, đo bề rộng, độ liên tục, số mảnh, độ gợn và chấm mức trừ. Đã dùng các câu lời khuyên mới cho thiếu rộng, vượt rộng và đứt đoạn/khấc. Vị trí so với nướu đọc từ `finish_line.margin_above_gingiva_mm` (nếu có) và phát câu "còn hơi cao" khi > 0,5 mm; pipeline hiện chưa đo được trường này nên luôn ghi chú cần người chấm.

### Tiêu chí 5 - Độ mịn của bề mặt phục hình (3 điểm)

Mức độ đồng đều của bề mặt cùi răng sau sửa soạn, xác định dựa trên sự hiện diện, mật độ, chiều sâu, chiều rộng và mức độ phân bố của các bất thường hình học: rãnh do mũi khoan, vết khía, vết xước, gờ lồi, bậc chuyển tiếp không mong muốn và vùng gồ ghề cục bộ. Bề mặt mịn tốt là bề mặt liên tục, tương đối đồng nhất, không có rãnh/gờ bất thường rõ rệt, không có bậc nhấp nhô đột ngột và không có khuyết hình học ảnh hưởng hình dạng tổng thể.

Các vùng cần đánh giá: bề mặt thành trục, rìa cắn, vùng góc chuyển tiếp, vùng gần đường hoàn tất. Yêu cầu: phân vùng mô hình; phát hiện vị trí và mức độ nghiêm trọng (chiều sâu, rộng, diện tích, mật độ, phân bố); phân biệt vết khía nông đều do sửa soạn với khuyết tật bất thường; không đánh đồng độ mịn với độ thuôn/bo góc/hình thể; không tính nhiễu quét, lỗ dữ liệu hoặc sai số mesh là khuyết tật thật. Nếu dữ liệu không đủ chất lượng phải trả về không đánh giá được thay vì suy đoán. Điểm tối đa 3:

| Trừ | Điều kiện |
| ---: | --- |
| 1 | Vết xước hoặc vết khía nông, khu trú, dài và rộng nhỏ; rãnh nông do mũi khoan không tạo biến dạng đáng kể; gờ lồi hoặc vùng gồ ghề nhẹ, khu trú |
| 2 | Nhiều vết xước hoặc rãnh do mũi khoan có chiều sâu, chiều rộng rõ rệt; gờ lồi, vùng lõm hoặc bậc nhấp nhô cục bộ làm gián đoạn tính liên tục; bất thường phân bố trên nhiều vùng của cùi răng |
| 3 | Rãnh sâu, rộng hoặc nhiều khuyết tật nghiêm trọng; gờ lồi lớn, bậc nhấp nhô rõ rệt hoặc vùng gồ ghề lan rộng; bề mặt mất tính liên tục và đồng đều trên diện rộng |

**Lời khuyên**

- Trường hợp 1 (bậc nhỏ, khu trú): "Bề mặt cùi răng còn một số gờ lồi hoặc vùng gồ ghề nhỏ, còn một số bậc nhấp nhô nhỏ tại vùng chuyển tiếp. Bạn hãy kiểm tra lại hướng di chuyển của mũi khoan và làm đều vùng tiếp giáp bằng thao tác hoàn thiện nhẹ nhàng. Chú ý không làm mất các góc chuyển tiếp giải phẫu cần thiết, giữ nguyên hình thể và độ thuôn đã đạt được nhé. Mình đề xuất bạn dùng mũi khoan mài mịn với kích thước phù hợp nè."
- Trường hợp 2 (nhiều gờ lồi, vùng gồ ghề, bậc nhấp nhô rõ rệt phân bố trên nhiều mặt): "Bề mặt cùi răng chưa đồng đều, còn nhiều gờ lồi, bậc nhấp nhô và vùng gồ ghề, cho thấy quá trình chuyển tiếp giữa các vùng mài chưa đồng đều. Bạn cần thực hiện thao tác mài theo trình tự, từng vùng có hệ thống và tránh tạo các vùng lồi lõm do mài không đều kiểm soát sự tiếp xúc của mũi khoan với bề mặt răng, duy trì hướng di chuyển ổn định và kiểm tra sự liên tục giữa các vùng sau mỗi giai đoạn sửa soạn. Sau khi hoàn thiện, hãy kiểm tra lại hình thể và kích thước cùi răng nhé."
- Trường hợp 3 (gồ ghề nghiêm trọng, lan rộng, biến dạng hình thể): "Bề mặt cùi răng còn nhiều bất thường hình học, ảnh hưởng đáng kể đến độ đồng đều và tính liên tục. Bạn cần rà soát lại toàn bộ quá trình sửa soạn, xác định các vùng có khuyết tật và thực hiện hoàn thiện theo hướng dẫn của giảng viên. Đặc biệt, cần tránh mài thêm quá mức để loại bỏ khuyết tật vì có thể làm thay đổi độ thuôn, kích thước và hình thể cùi răng đã đạt yêu cầu."

**Trạng thái code**: đã chấm mức trừ bằng độ nhám (`roughness_um`) và độ lệch cục bộ (`residual_p95_um`), đã chạy đủ 3 câu lời khuyên.

### Tiêu chí 6 - Độ nguyên vẹn của mô răng liền kề (3 điểm)

Khi áp vào vùng răng bị giảm kích thước, thì có 2 răng kế bên: chồng 2 hình 3D trước/sau và xem xét 2 răng kế bên đó có bị giảm kích thước hay bị lẹm gì không.

Mức độ bảo tồn cấu trúc giải phẫu và tính toàn vẹn bề mặt của các răng nằm kế cận răng được sửa soạn, sau khi hoàn thành quá trình sửa soạn cùi răng. Một răng liền kề được xem là nguyên vẹn khi không xuất hiện các tổn thương mới do quá trình sửa soạn gây ra: vết khía, vết xước, rãnh do mũi khoan, mất mô răng, khuyết men hoặc ngà răng, và các biến dạng bất thường trên bề mặt răng. Cần phân biệt tổn thương do sửa soạn với khiếm khuyết đã tồn tại trước đó.

Các loại tổn thương cần nhận diện:

- **Vết xước bề mặt**: các đường xước dạng tuyến tính, đơn lẻ hoặc nhiều đường song song, thường khu trú tại mặt bên hướng về răng được sửa soạn.
- **Rãnh do mũi khoan**: rãnh lõm có chiều dài và chiều sâu nhất định, tuyến tính hoặc cong; dấu hiệu nghi ngờ mất mô răng do tiếp xúc dụng cụ.
- **Khuyết mô răng**: vùng lõm hoặc mất mô khu trú, thay đổi đường viền giải phẫu ban đầu; có thể liên quan tổn thương men hoặc ngà.
- **Mẻ hoặc nứt mô răng**: vùng mẻ men hoặc đường nứt bất thường; cần xác nhận bằng khám lâm sàng khi nghi ngờ.

| Trừ | Điều kiện |
| ---: | --- |
| 1 | Vết xước nông, nhỏ, khu trú trên bề mặt thạch cao; một hoặc một số đường xước dạng tuyến tính nhưng không tạo thành rãnh lõm rõ rệt, không làm thay đổi đường viền giải phẫu |
| 2 | Rãnh do mũi khoan có chiều sâu và chiều rộng rõ rệt; có vùng khuyết hoặc mất mô răng khu trú; đường viền giải phẫu bị thay đổi nhẹ đến trung bình |
| 3 | Vùng mất mô răng rõ rệt, khuyết sâu, rộng, mẻ răng hoặc nhiều rãnh do mũi khoan gây tổn thương trên diện rộng; làm biến dạng đáng kể đường viền giải phẫu hoặc cấu trúc bề mặt răng |

**Lời khuyên**

- Vết xước bề mặt:
  - Trường hợp 1 (một hoặc một số vết xước nông, nhỏ, khu trú): "Răng liền kề đã xuất hiện một số vết xước nhỏ trên bề mặt. Trong những lần thực hành tiếp theo, bạn cần chú ý kiểm soát hướng di chuyển của mũi khoan, tránh để dụng cụ tiếp xúc với mặt bên của răng kế cận. Hãy duy trì khoảng cách an toàn và sử dụng phương tiện bảo vệ răng liền kề khi sửa soạn nhé."
  - Trường hợp 2 (nhiều vết xước, phân bố trên vùng rộng): "Răng liền kề xuất hiện nhiều vết xước, cho thấy quá trình kiểm soát dụng cụ chưa tốt. Bạn cần chú ý hơn đến hướng nghiêng và biên độ di chuyển của mũi khoan, đặc biệt tại vùng tiếp xúc giữa hai răng. Trong những lần thực hành sau, hãy sử dụng dải bảo vệ hoặc dụng cụ bảo vệ mặt bên răng kế cận để hạn chế tiếp xúc ngoài ý muốn."
- Rãnh do mũi khoan:
  - Trường hợp 1 (rãnh nông, nhỏ, khu trú): "Răng liền kề đã xuất hiện rãnh nhỏ nghi ngờ do tiếp xúc với mũi khoan. Bạn cần chú ý kiểm soát đầu mũi khoan khi thao tác ở vùng mặt bên, tránh để phần thân hoặc đầu dụng cụ chạm vào răng kế cận. Hãy sử dụng phương tiện bảo vệ phù hợp và duy trì tầm nhìn tốt trong suốt quá trình sửa soạn."
  - Trường hợp 2 (rãnh rõ rệt, có chiều sâu và chiều rộng nhất định): "Răng liền kề đã xuất hiện rãnh do tiếp xúc với dụng cụ sửa soạn, cho thấy nguy cơ mất mô răng. Bạn cần dừng thao tác tại vùng này, đánh giá tổn thương và chú ý bảo vệ răng kế cận tốt hơn trong những lần thực hành tiếp theo."
- Khuyết mô răng:
  - Trường hợp 1 (vùng khuyết nhỏ, khu trú): "Răng liền kề xuất hiện vùng khuyết khu trú, cho thấy đã có sự mất mô răng ngoài ý muốn. Bạn cần chú ý giữ khoảng cách giữa mũi khoan và răng kế cận, đặc biệt khi sửa soạn vùng mặt bên. Trong những lần thực hành tiếp theo, hãy sử dụng dải bảo vệ kim loại hoặc phương tiện bảo vệ thích hợp để hạn chế nguy cơ tổn thương."
  - Trường hợp 2 (vùng mất mô rõ rệt, làm thay đổi đường viền giải phẫu): "Răng liền kề đã xuất hiện vùng mất mô răng rõ rệt, làm thay đổi hình thái bề mặt ban đầu. Bạn cần dừng thao tác, đánh giá mức độ tổn thương và có hướng xử trí phù hợp. Trong những lần thực hành tiếp theo, hãy kiểm soát chặt chẽ vị trí đầu mũi khoan, sử dụng dụng cụ bảo vệ răng kế cận và tránh đưa mũi khoan quá sát mặt bên răng."
- Mẻ hoặc nứt mô răng:
  - Trường hợp 1 (vùng mẻ răng nhỏ): "Răng liền kề có dấu hiệu mẻ răng khu trú. Bạn cần chú ý kiểm soát lực tác động và hướng di chuyển của dụng cụ, tránh để mũi khoan va chạm trực tiếp vào răng kế cận. Hãy sử dụng phương tiện bảo vệ phù hợp khi sửa soạn các mặt bên và báo cáo giảng viên để đánh giá vùng men bị tổn thương."
  - Trường hợp 2 (vùng mẻ lớn hoặc nghi ngờ nứt mô răng): "Răng liền kề có dấu hiệu tổn thương cấu trúc, nghi ngờ mẻ hoặc nứt mô răng. Bạn cần dừng thao tác và thông báo ngay cho giảng viên để kiểm tra lâm sàng, xác định mức độ tổn thương và hướng xử trí. Không tự ý mài hoặc loại bỏ vùng tổn thương khi chưa có đánh giá chuyên môn. Trong những lần thực hành tiếp theo, hãy chú ý bảo vệ răng kế cận và kiểm soát lực, hướng thao tác của dụng cụ."

**Quy tắc phản hồi khi phát hiện tổn thương răng liền kề**

- Không hướng dẫn sinh viên tiếp tục mài lên vùng răng liền kề bị tổn thương.
- Không đề xuất loại bỏ vùng khuyết men, ngà hoặc làm nhẵn vùng tổn thương bằng cách mài thêm.
- Phân biệt vết xước bề mặt với rãnh mất mô răng và tổn thương cấu trúc.
- Khi phát hiện tổn thương rõ rệt, khuyến nghị dừng thao tác và báo cáo giảng viên.
- Khi nghi ngờ nứt hoặc mẻ răng, yêu cầu kiểm tra lâm sàng để xác nhận.
- Đưa ra lời khuyên tập trung vào phòng ngừa: sử dụng dải bảo vệ, kiểm soát hướng và lực tác động, duy trì tầm nhìn và kiểm soát đầu mũi khoan.
- Nếu không có dữ liệu trước sửa soạn, không khẳng định tổn thương chắc chắn do sinh viên gây ra.

**Cách đo (chồng 2 hình 3D trước/sau, hàm `adjacent_tissue_summary`)**:

1. Trên mesh B đã đăng ký, gắn cờ "đã mài" cho đỉnh có độ mài B→A ≥ `--prepared-threshold-mm`; cụm liên thông gần tâm ROI nhất là vùng răng được mài. Vùng này cho biết phạm vi của răng cùi theo trục gần-xa và trục rìa cắn.
2. Lấy hai cửa sổ kế cận: phía gần và phía xa của vùng đó, rộng 6 mm tính từ mép vùng mài, trong khoảng chiều cao rìa cắn của vùng mài ± 2 mm. Đây là bề mặt 2 răng kế bên.
3. Nền nhiễu là trung vị độ mài B→A trên phần chưa mài của hai cửa sổ (thường ~0,07-0,10 mm).
4. Ứng viên tổn thương là các mảng liên thông có độ mài ≥ ngưỡng nằm trong hai cửa sổ, hướng về phía gần/xa (cos với trục gần-xa ≥ 0,7), diện tích ≥ 1 mm².
5. Phân loại theo diện tích và độ sâu vượt nền (phân vị 90):

| Loại | Điều kiện | Mức trừ |
| --- | --- | ---: |
| `scratch` (vết xước nông, nhỏ) | diện tích < 2 mm² và sâu vượt nền p90 < 0,35 mm | 1 |
| `groove` (rãnh do mũi khoan) | diện tích < 8 mm² và sâu vượt nền p90 < 0,8 mm | 2 |
| `defect` (mất mô rõ rệt) | còn lại | 3 |

Kết quả ghi vào `features.adjacent`: `status` `clear`/`lesion`, `lesions` (loại, mức, bên gần/xa, diện tích, độ sâu), `baseline_mm`, `neighbor_points`, `lesion_total_area_mm2`. Rubric trừ theo mức nặng nhất và phát lời khuyên loại × mức (mức 3 dùng câu mức 2); `clear` được 3 điểm. `defect` chưa tự phân biệt được mẻ/nứt nên chỉ dùng câu khuyết mô.

**Trạng thái code**: đã đo và chấm. Ngưỡng diện tích/độ sâu là heuristic tạm thời, cần giảng viên đối chiếu. Nếu không đủ điểm bề mặt hai răng kế cận (< 200 đỉnh trong hai cửa sổ) thì `features.adjacent` rỗng → mục trả `khong_danh_gia_duoc`.

### Các phép đo mới phục vụ bảng tiêu chí

- `surface_taper`: góc thuôn từng thành, fit đường sinh theo 24 cung quanh trục răng lấy từ vòng đường hoàn tất, kèm residual, spread và số cung.
- `plane`: góc giữa hai nửa bình diện (nửa dưới và nửa trên theo chiều cao) của mỗi thành, góc của cả bề mặt với trục răng, góc và độ nghiêng của mặt vát rìa cắn.
- `wall_halves`: độ mài nửa mặt dưới (phía đường hoàn tất) và nửa mặt trên (phía mặt cắn) của từng thành.
- `finish_line.finish_line_type`: `chamfer` hay `shoulder`, phân loại theo góc của dải băng đường hoàn tất so với trục răng (`margin_band_axis_cos >= 0.85` là shoulder).
- `finish_line.margin_above_gingiva_mm` (tùy chọn, chưa đo trong pipeline): khoảng cách đường hoàn tất ở trên nướu; > 0,5 mm thì phát lời khuyên "còn hơi cao".
- `adjacent`: `{"status": "clear"|"lesion", "lesions": [{"type": "scratch"|"groove"|"defect", "severity": 1|2|3, "side": "mesial"|"distal", "area_mm2", "depth_p90_mm", "excess_p90_mm", "details"}], "baseline_mm", "neighbor_points", "lesion_total_area_mm2"}` — kết quả chồng B/A trên bề mặt hai răng kế cận (mục Độ nguyên vẹn mô răng liền kề).

### Các cổng chất lượng dữ liệu

- `registration.rmse_mm > 0.3 mm`: mọi tiêu chí trả `khong_danh_gia_duoc`, không xuất lời khuyên.
- Thiếu `finish_line` hoặc `continuity < 0.5`: mục Đường hoàn tất trả `khong_danh_gia_duoc`.
- Không có vòng đường hoàn tất đủ tin cậy hoặc không có thành nào đo được góc thuôn (residual > 0,8 mm, spread > 12°, |góc| > 40°, dưới 2 cung): mục Độ thuôn trả `khong_danh_gia_duoc`.
- Độ nguyên vẹn mô răng liền kề: chấm theo `features.adjacent` (`clear`/`lesion`); không đủ bề mặt hai răng kế cận trong hai cửa sổ (hoặc thiếu/rỗng) thì trả `khong_danh_gia_duoc`.
- Vị trí đường hoàn tất so với nướu: chỉ chấm khi có `finish_line.margin_above_gingiva_mm`; thiếu thì ghi chú cần người chấm.

### Trạng thái code của từng tiêu chí

| Tiêu chí | Chấm điểm | Lời khuyên |
| --- | --- | --- |
| 1. Hình thể và độ mài giảm kích thước | Đủ (trừ 2 nhánh không có phép đo) | Đủ cho các dải độ mài, bình diện không rõ, mặt vát rìa cắn; **thiếu** 2 câu cho mất gờ bên và góc nhọn rìa cắn |
| 2. Độ thuôn | Đủ, có cổng chất lượng | Đủ 4 nhóm câu |
| 3. Các góc chuyển tiếp | Đủ mức trừ | Đủ 3 câu theo mức trừ 1/2/3 |
| 4. Đường hoàn tất | Đủ kích thước/liên tục; vị trí so với nướu nếu có `margin_above_gingiva_mm` | Đủ: thiếu rộng, vượt rộng, trên nướu (khi có trường), đứt đoạn/khấc |
| 5. Độ mịn bề mặt | Đủ | Đủ 3 câu |
| 6. Độ nguyên vẹn mô răng liền kề | Đủ: chồng B/A đo 2 răng kế cận (2 cửa sổ gần/xa); ngưỡng heuristic, chưa có mẻ/nứt riêng | Đủ 3 nhóm câu xước/rãnh/khuyết theo mức (khi có tổn thương) |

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

### 8. `features.prepared_surface` (dùng cho tiêu chí 3 và 5 của bảng tiêu chí mới)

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

Các số đo này **không còn tính điểm ở bảng kiểm cũ** (mục 7 đã bị bỏ). Chúng được dùng cho bảng tiêu chí mới: `sharpness_deg` và `crease_fraction` chấm "Các góc chuyển tiếp" (tiêu chí 3), còn `roughness_um` và `residual_p95_um` chấm "Độ mịn của bề mặt phục hình" (tiêu chí 5).

Với ca R1-4: bề mặt rất nhẵn (9.8 µm), không có khấc, góc bo 6.4°.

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

Tổng điểm tối đa = 9.0, bằng tổng cột `Tốt` của bảng kiểm sau khi bỏ mục 7 (`Bề mặt cừi răng`): 0.5 + 1.5 + 2 + 1.5 + 1.5 + 2.0.

Report hiện tại:

```json
{
  "score": 2.75,
  "evaluated_weight": 8.5,
  "total_weight": 9.0,
  "manual_weight": 0.5,
  "normalized_score": 0.324,
  "percent": 30.6,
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
| **Tổng** | **9.0** | | **2.75 / 9.0 (30.6%)** |

- `score`: tổng điểm tự động.
- `evaluated_weight`: điểm tối đa của các mục chấm tự động (8.5).
- `manual_weight`: điểm của mục còn phải chấm tay (0.5).
- `normalized_score`: `score / evaluated_weight`.
- `percent`: `score / total_weight`, tức điểm cuối cùng trên thang 9 điểm của bảng kiểm cũ (mục 7 đã bỏ).
- `verdict`: `truot` nếu có bất kỳ mục nào `truot`; ngược lại `tot` khi đạt ≥ 90% điểm tự động, `trung_binh` khi ≥ 60%, còn lại `kem`.

### Cách đọc report này trong research

1. Kiểm tra `registration.rmse_mm`: nếu lớn, sửa căn chỉnh trước khi tin vào metric.
2. Kiểm tra `axes`: đổi `--incisal-axis` nếu mặt `incisal`/`lingual` bị hoán đổi.
3. Mở A/B trong Meshmixer hoặc MeshLab, so `roi.center_mm`, `finish_line.ring_center_mm` và `ring_radius_mm` với vị trí đường hoàn tất thật.
4. Nhờ bác sĩ xác nhận ngưỡng reduction, taper và định nghĩa bề rộng đường hoàn tất.
5. Sau khi có vài chục ca được giảng viên chấm, thay rule engine bằng mô hình phân loại trên các đặc trưng trong `features`.

## Hạn chế đã biết

Những chỗ chưa đủ tin cậy, cần biết trước khi dùng điểm số:

- Mới có một ca (`R1-4`). Toàn bộ ngưỡng (`Tốt / Trung bình / Kém`) là tạm thời.
- Hai file STL là scan mẫu thạch cao, có sai lệch hệ thống giữa A và B. Ngưỡng `0.3 mm` cho "đã mài" vì thế có thể cắt lẹm hoặc lấn sang vùng chưa mài; hãy thử `--prepared-threshold-mm` khác nhau và xem `continuity` thay đổi ra sao.
- Taper đang fit bằng mặt phẳng, nên bị loại khi thành cong (residual > 0.25 mm). Cần thay bằng fit trụ/đường sinh để chấm được mục 3-5 đầy đủ.
- Mục 2 (`mài hở so với răng đối diện`) và mục 5 (`còn tiếp xúc răng kế`) cần scan hàm đối diện và nhãn răng kế, hiện chưa có.
- Độ nguyên vẹn mô răng liền kề mới đo bằng chênh lệch B/A trên hai cửa sổ kế cận (ngưỡng 1 mm²; 0,35/0,8 mm là tạm thời). Vùng nhiễu đăng ký hoặc scan lệch > 0,3 mm có thể báo nhầm thành vết xước; chưa tách được mẻ/nứt và chưa đối chiếu được khiếm khuyết có sẵn trước sửa soạn.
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

Một câu hỏi cần trả lời trước khi tinh chỉnh: ca `R1-4` được giảng viên chấm thực tế bao nhiêu điểm? Nếu thầy cô chấm 7-8/10 mà tool ra 2.75/9 (bảng cũ) hoặc 11/17 đã chấm (bảng mới) thì sai số nằm ở reduction/lingual (do trục răng), không phải ở mục 6 (đang ra `tot`).
