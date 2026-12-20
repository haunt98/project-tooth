# Project

## Transcript

```txt
Phương án 1: Định dạng .stl là 2 file A và B
Hình B: hình răng cửa ban đầu, nguyên vẹn(cụ thể R11)
Hình A: hình răng cửa(R11) đã được mài giảm kích thước, giảm các mặt (rìa cắn, mặt ngoài, mặt trong, 2 mặt bên)

Phương án 2: Định dạng .mix, .bin
Là mỹ đã chồng 2 cái hình A B đó vào một hình í, cũng đo các chỉ số như cái bảng kiểm
```

## Tóm tắt

- Nhập: cặp STL toàn hàm trên — **B** răng nguyên, **A** răng đã mài.
- Xử lý: đăng ký B→A, đo độ mài, độ thuôn, đường hoàn tất, bề mặt cừi răng, răng kế cận; chấm bằng rule engine hình học (`numpy` + `scipy`, **không dùng ML**).
- Xuất: `report.json` gồm `scoring` (bảng kiểm cũ, 9 điểm) và `rubric` (6 tiêu chí mới, 20 điểm kèm lời khuyên), cùng website nội bộ.

## Dữ liệu & bảng kiểm

- `data/R1-4, B_UpperJaw.stl` — răng nguyên (744.071 tam giác); `data/R1-4, A_UpperJaw.stl` — răng đã mài (728.804 tam giác). STL nhị phân CEREC/inLab, toàn hàm trên.
- `stl/` có thêm các cặp R1-1, R1-2, R1-4, R1-5, R1-7 (`*.stl` bị ignore).
- `R1-4, da shaoe.bin` (Meshmixer CCB2, header `R1 Before/After`) và `R1-11 da shape.mix` (scene Meshmixer) chỉ để tham chiếu; `.mix` trỏ R1-11 còn STL là R1-4 → phải ghép đúng cặp trước khi đo.
- `standard.jpg`: bảng kiểm tiền lâm sàng mài cừi răng cửa toàn sứ (`Tốt / Trung bình / Kém / Trượt`).
- Bộ tiêu chí mới và **nguyên văn toàn bộ câu lời khuyên** nằm trong `src/dental_standards/rubric.py`.

## Cài đặt & chạy

```bash
uv sync
uv run dental-standards --output report.json   # mặc định đọc cặp R1-4 trong data/
uv run pytest -q && uv run ruff check . && uv run ty check src
```

Một lượt phân tích tốn ~8 s CPU và ~870 MB RAM.

### Tùy chọn CLI chính

| Tùy chọn | Ý nghĩa |
| --- | --- |
| `--before`, `--after`, `--output` | 2 file STL và file JSON kết quả. |
| `--roi auto\|center`, `--roi-center X,Y,Z` | ROI tự động theo cụm đã mài, hoặc cầu thủ công. |
| `--roi-strategy anterior\|largest`, `--roi-radius-mm` | Chọn cụm phía trước/lớn nhất; bán kính ROI (mặc định `3.5`). |
| `--detail-radius-mm` | Bán kính vùng đo đường hoàn tất/bề mặt (mặc định `6.0`), phải chứa trọn cừi răng. |
| `--prepared-threshold-mm` | Độ sâu coi là "đã mài" (mặc định `0.3`); tăng khi hai scan lệch hệ thống. |
| `--roi-min-distance-mm`, `--roi-max-distance-mm`, `--roi-cluster-radius-mm` | Lọc cụm đã mài. |
| `--incisal-axis`, `--labial-axis` | Hệ trục răng; mặc định rìa cắn `+Z`, mặt ngoài `-Y`. |
| `--sample-points`, `--target-points`, `--icp-iterations`, `--max-correspondence-mm` | Tham số ICP. |
| `--no-register` | Bỏ qua đăng ký nếu hai STL đã cùng hệ tọa độ. |

### Chạy bằng Docker

`Dockerfile` dùng `python:3.12-slim`, `uv sync --frozen --no-dev`, user không phải root, `HEALTHCHECK` gọi `/health`, nghe `0.0.0.0:8000`.

```bash
docker build -t dental-standards .
docker run --rm -p 127.0.0.1:8000:8000 dental-standards
# có sẵn ca trong dropdown:
docker run --rm -p 127.0.0.1:8000:8000 \
  -v "$PWD/stl:/app/stl:ro" -v "$PWD/data:/app/data:ro" dental-standards
```

## Website chấm điểm cùi răng

```bash
uv run python -m dental_standards.web   # hoặc: uv run dental-web
```

Mở `http://127.0.0.1:8000`. Tùy chọn: `--host`, `--port`, `--cases-dir` (lặp lại được; mặc định `stl/`, `data/`), `--auth-user`, `--auth-password` (hoặc env `DENTAL_WEB_USER`, `DENTAL_WEB_PASSWORD`), `--rate-limit` (mặc định 60 yêu cầu/phút/IP), `--max-concurrent-analyses` (mặc định 2).

- **Nhập**: chọn ca có sẵn (quét `stl/` + `data/`) hoặc tải 2 file STL lên (lưu tạm, xóa sau khi phân tích); có tùy chọn nâng cao trùng cờ CLI.
- **Ra**: điểm tổng /20, 6 thẻ tiêu chí (lỗi bị trừ, số đo), lời khuyên, bảng số đo chi tiết, JSON đầy đủ.
- **API**: `GET /health`, `GET /api/cases`, `POST /api/upload?role=before|after[&session=...]` (body = byte STL, trả `session`), `POST /api/analyze` với `{"case": "R1-4", "options": {...}}` hoặc `{"session": "...", "options": {...}}`. Lỗi: `{"error": "..."}` + HTTP 400/413/429/500.
- **Bảo vệ**: khi đặt user/password, mọi đường dẫn trừ `GET /health` yêu cầu HTTP Basic Auth (`401` kèm `WWW-Authenticate`); giới hạn tần suất theo IP (`429` + `Retry-After`), giới hạn số lượt phân tích đồng thời (`429` + `Retry-After`), và tự xóa phiên upload bỏ dở quá 30 phút.

## Quy tắc chấm điểm

Rule engine tất định, 2 hệ điểm độc lập.

### 1. Rubric mới (`rubric`, 20 điểm)

| Tiêu chí | Tối đa | Tốt | Khá | Trung bình | Không đạt |
| --- | ---: | --- | --- | --- | --- |
| Hình thể và độ mài giảm kích thước | 4 | 3-4 | 2 | 1 | 0 |
| Độ thuôn | 3 | 3 | 2 | 1 | 0 |
| Các góc chuyển tiếp | 3 | 3 | 2 | 1 | 0 |
| Đường hoàn tất | 4 | 3-4 | 2 | 1 | 0 |
| Độ mịn của bề mặt phục hình | 3 | 3 | 2 | 1 | 0 |
| Độ nguyên vẹn của mô răng liền kề | 3 | 3 | 2 | 1 | 0 |

- **Trừ điểm mỗi mục**: bắt đầu từ `max_points`; mỗi **nhóm lỗi** chỉ trừ một lần với mức nặng nhất trong nhóm; các nhóm cộng dồn, kẹp về 0:
  `points = max(0, max_points − Σ điểm trừ các nhóm)`.
- **Không đủ dữ liệu**: mục đó `grade = khong_danh_gia_duoc`, `points = null`, loại khỏi tổng; các mục khác vẫn chấm.
- **Tổng**: `score = Σ points`, `evaluated_max_points = Σ max_points` (các mục chấm được), `max_points = 20`, `percent = 100 × score / evaluated_max_points`.
- **Xếp loại chung**: `percent ≥ 85%` Tốt; `≥ 65%` Khá; `≥ 45%` Trung bình; còn lại Không đạt; không mục nào chấm được → `khong_danh_gia_duoc`, `percent = null`.
- **Lời khuyên**: mỗi lỗi trong `deductions` sinh 1 lời khuyên; trùng `(loại tổn thương, mức trừ)` chỉ phát 1 lần; mục sạch hoặc `khong_danh_gia_duoc` thì không có; `severity` tăng dần `info` → `warning` → `error`.

**Cổng chất lượng dữ liệu (trả `khong_danh_gia_duoc`)**

- `registration.rmse_mm > 0.3 mm`: mọi tiêu chí, không xuất lời khuyên.
- Thiếu `finish_line` hoặc `continuity < 0.5`: mục Đường hoàn tất.
- Không có vòng đủ tin cậy hoặc không có thành nào đo được góc thuôn: mục Độ thuôn.
- Không đủ bề mặt hai răng kế cận (< 200 đỉnh trong hai cửa sổ) hoặc thiếu `features.adjacent`: mục Độ nguyên vẹn.
- Vị trí đường hoàn tất so với nướu: chỉ chấm khi có `finish_line.margin_above_gingiva_mm`; thiếu thì ghi chú, không trừ.

**Khóa JSON**: `criteria[]` (`key`, `label`, `max_points`, `points`, `grade`, `grade_label`, `deductions[]`, `notes[]`, `evidence{}`), `score`, `evaluated_max_points`, `max_points`, `percent`, `grade`, `grade_label`, `advice[]` (`criterion`, `criterion_label`, `severity`, `title`, `message`).

Ví dụ R1-4: `0 + 3 + 3 + 2 + 3 + 1 = 12` → **12 / 20 = 60% → Trung bình**.

### 2. Bảng kiểm cũ (`scoring`, 9 điểm)

| Mục | Khóa | Trọng số |
| --- | --- | ---: |
| 1. Chuẩn bị mẫu hàm (chấm tay) | `model_setup` | 0.5 |
| 2. Mài hạ thấp rìa cắn | `incisal_reduction` | 1.5 |
| 3. Mài mặt ngoài | `labial_surface` | 2.0 |
| 4. Mài mặt trong | `lingual_surface` | 1.5 |
| 5. Mài mặt bên | `proximal_surface` | 1.5 |
| 6. Đường hoàn tất | `finish_line` | 2.0 |
| **Tổng** | | **9.0** |

Mục 7 (`Bề mặt cừi răng`, 1.0 điểm) đã bỏ ở bảng cũ; các số đo của nó dùng cho tiêu chí 3 và 5 của rubric.

| `status` | `tot` | `trung_binh` | `kem` | `truot` | `khong_danh_gia_duoc` |
| --- | ---: | ---: | ---: | ---: | --- |
| Hệ số | 1.0 | 0.5 | 0.0 | 0.0 | không tính |

- `points = weight × hệ số`; `score = Σ points`; `evaluated_weight = Σ weight` các mục chấm được (8.5); `manual_weight = 9.0 − evaluated_weight` (0.5); `normalized_score = score / evaluated_weight`; `percent = 100 × score / 9.0`.
- `verdict`: `truot` nếu có mục `truot`; ngược lại `tot` khi `score / evaluated_weight ≥ 0.9`, `trung_binh` khi `≥ 0.6`, còn lại `kem`.
- Ví dụ R1-4: **2.75 / 9.0 (30.6%)**, `verdict = kem`.

## Đo gì cho 6 tiêu chí mới

| # | Tiêu chí | Cách đo / ngưỡng trừ điểm | Trạng thái |
| ---: | --- | --- | --- |
| 1 | Hình thể, độ mài | `reduction` từng mặt: mặt thường đạt 1-1,5 mm, rìa cắn 1,5-2 mm; lệch dải trừ −1/−2/−3. Bình diện: rõ khi 2 nửa lệch > 12° và bề mặt không nằm ngang (góc với trục ≥ 25°), else −1/−2. Mặt vát rìa cắn: góc với trục 12-20° (mờ) hoặc < 12°/nghiêng ngoài (không rõ). | Đủ, trừ 2 nhánh chưa có phép đo: mất gờ bên, góc nhọn rìa cắn |
| 2 | Độ thuôn | Góc taper từng thành từ fit đường sinh 24 cung quanh trục lấy từ vòng; trục tin cậy khi vòng `radius ≥ 1.5`, `continuity ≥ 0.6`, `height_range ≤ 5`; thành tin cậy khi ≥ 2 cung, residual ≤ 0,8 mm, spread ≤ 12°, \|góc\| ≤ 40°. Mục tiêu 3-8°; 1-3°/8-10° hoặc 2 thành song song → −1; 0-1°/>10° → −2; phân kỳ → −3. | Đủ |
| 3 | Góc chuyển tiếp | Mức trừ từ `sharpness_deg` (p95 normal lệch) > 20/30/45° và `crease_fraction` > 0,002/0,005/0,02 → −1/−2/−3. | Đủ |
| 4 | Đường hoàn tất | Vòng dò từ biên vùng mài: `continuity ≥ 0.95`, 1 mảnh, `max_gap ≤ 0.5`, `waviness ≤ 0.35`. Loại `shoulder` khi `margin_band_axis_cos ≥ 0.85`, else `chamfer`. Rộng đạt: chamfer 0,3-0,8 mm, shoulder 0,8-1,2 mm; vượt ngưỡng trừ −1…−4. | Đủ; vị trí so với nướu chỉ khi có `margin_above_gingiva_mm` |
| 5 | Độ mịn bề mặt | `roughness_um` ≤ 50/120/250 và `residual_p95_um` ≤ 120/250/400 → trừ 0/−1/−2/−3 (lấy mức nặng hơn). | Đủ |
| 6 | Răng liền kề | Chồng B/A trên 2 cửa sổ gần/xa (6 mm kể từ mép vùng mài, cao ±2 mm), nền nhiễu = trung vị vùng chưa mài. Mảng ≥ 1 mm², hướng gần/xa (cos ≥ 0,7): `scratch` (<2 mm², vượt nền p90 <0,35 mm) → −1; `groove` (<8 mm², <0,8 mm) → −2; else `defect` → −3. | Đủ; ngưỡng heuristic, chưa tách được mẻ/nứt |

Phép đo phụ trong `features`: `surface_taper` (góc thuôn/cung), `plane` (góc bình diện, góc/nghiêng mặt vát), `wall_halves` (độ mài nửa trên/dưới), `finish_line`, `prepared_surface`, `adjacent`, `reduction`. Khối `taper` cũ (fit mặt phẳng) bị loại thành cong khi residual > 0,25 mm — với R1-4 bị loại cả 3 thành.

## `report.json`

Gồm `inputs`, `registration`, `roi`, `axes`, `features`, `scoring`, `rubric`.

| Nhóm | Ý nghĩa / giá trị R1-4 |
| --- | --- |
| `registration` | `method` (centroid+icp / pca+icp), `rmse_mm` (`0.134`); > 0,3 mm thì rubric không chấm. |
| `roi` | `method`, `center_mm` (trên mặt labial, không phải trục răng), `radius_mm` 3.5, `detail_radius_mm` 6.0, số đỉnh. |
| `axes` | `incisal` (mặc định +Z), `labial` (-Y), `mesial` suy ra; normal đa số hướng -Z, thử `--incisal-axis 0,0,-1` nếu mặt bị ngược. |
| `features.reduction` | Trung vị mm đã mài (R1-4): incisal 2.84, labial 2.13, lingual 0.40, mesial 1.40, distal 1.75. |
| `features.finish_line` | `continuity` 0.96, `width_mm` 1.09, `waviness_mm` 0.21, `ring_radius_mm` 2.37, `ring_center_mm`, `fragments`, `max_gap_mm`, `finish_line_type` (`chamfer`). |
| `features.prepared_surface` | `roughness_um` 9.8, `residual_p95_um` 19.4, `crease_fraction` 0, `sharpness_deg` 6.4. |
| `features.adjacent` | `status` (`clear`/`lesion`), `lesions` (R1-4: 2 rãnh, 5.5 và 3.1 mm²), `baseline_mm` 0.095, `neighbor_points`. |
| `scoring` / `rubric` | Bảng kiểm cũ 2.75/9.0 (`kem`) và rubric 12/20 (`trung_binh`) như trên. |

## Hạn chế & cải thiện

- Mới có 1 ca có nhãn; mọi ngưỡng là tạm thời.
- Hai scan lệch hệ thống ~0,3 mm; ngưỡng "đã mài" 0,3 mm rất nhạy (thử `--prepared-threshold-mm`). Rìa labial của R1-4 bị trim → `continuity` có thể thấp oan.
- ICP tính cả vùng đã mài nên transform bị kéo; nên đăng ký trên vùng không đổi.
- Chưa có: tách răng/trục răng tự động, phát hiện undercut, vị trí đường hoàn tất so với nướu, đo với răng đối diện/răng kế (mục 2, 5 bảng cũ), phân biệt mẻ/nứt ở răng kề; mục 1 bảng cũ chấm tay 0,5 điểm.
- Cải thiện theo thứ tự: 20-30 ca có phiếu điểm giảng viên → tách răng + trục răng → taper fit trụ + undercut → đăng ký loại vùng mài → heatmap/PLY cho người đối chiếu → hiệu chuẩn ngưỡng (hoặc LogisticRegression), báo confusion matrix + Cohen's kappa.

## Tham khảo

- Gần nhất: **Dentsply Sirona `prepCheck`** (so bài mài với mẫu chuẩn); KaVo `Dental Teacher`, Planmeca `Compare`, E4D `Compare`; Li et al. `J Prosthet Dent` 2023 (`10.1016/j.prosdent.2023.10.010`); `Automatic Evaluation of Crown Preparation Using Image Processing` ([PMC7866943](https://pmc.ncbi.nlm.nih.gov/articles/PMC7866943/)); Alsharif et al. `BDJ Open` 2024 ([PMC11618475](https://pmc.ncbi.nlm.nih.gov/articles/PMC11618475/)).
- Tách răng: **MeshSegNet**, **TSegNet/TSGNet**, **ToothGroupNetwork**, **PointNet++**, **DGCNN**, **PointTransformer**; **PrepNet** ([PubMed 42874985](https://pubmed.ncbi.nlm.nih.gov/42874985/)); **3DTeethSeg'22** ([arXiv:2305.18277](https://arxiv.org/abs/2305.18277)) và **Teeth3DS+** ([arXiv:2210.06094](https://arxiv.org/abs/2210.06094)).
- Đường hoàn tất: [deep learning margin detection](https://www.sciencedirect.com/science/article/pii/S0022391323007692), [3D margin line](https://www.sciencedirect.com/science/article/pii/S0010482525013125). Sinh mão: **Tooth3dNet** ([PubMed 41985738](https://pubmed.ncbi.nlm.nih.gov/41985738/)).
- Chưa có model công khai ánh xạ 2 STL → `standard.jpg`; các công trình chỉ giải từng phần.
- Kế hoạch đánh giá: MAE mm/độ so với đo tay, Cohen's kappa/ICC, confusion matrix từng mục, so rule-only vs ML, mesh gốc vs đã đăng ký.
