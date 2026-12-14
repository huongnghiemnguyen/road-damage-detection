# Road Damage Detection Project

Detects 3 classes: pothole, crack, manhole from vehicle-mounted camera images,
to support road maintenance decisions. (Báo cáo và ghi chú viết bằng tiếng Việt.)

**Live demo:** https://huongnghiemnguyen.github.io/road-damage-detection/ (UI prototype, simulated data)

## Structure

| Folder | Content |
|---|---|
| `data/raw/` | Original Kaggle Road Damage Dataset: images, polygon labels, YOLO labels, COCO |
| `data/clean/` | Cleaned YOLO labels (Chapter 2) |
| `data/splits/` | Original train/val/test lists (random per image, leaks between neighbouring frames) |
| `data/splits_seq30/`, `data/splits_seq120/` | Re-split keeping each capture sequence whole (sequence gap 30 s / 120 s) |
| `notebooks/` | Chapter 2 (EDA), Chapter 3 (training, FPS re-measure, video) — run on Colab |
| `models/` | `best_final.pt` |
| `results/chapter2`, `chapter3`, `video` | Metrics, tables, figures, training logs |
| `demo/` | Demo video and SIMULATED report data (`mock_reports.json`) |
| `report/` | Word report, architecture figure (`report/figures/`) and `limitation_data_leakage.md` (Vietnamese limitation section, generated) |
| `docs/` | `ui_design_brief.md`: brief for the UI/UX design agent (screens, rules, sample data) |
| `report/references_apa.docx`, `.md` | APA 7 reference list (hanging indent, placeholders highlighted) built by `scripts/build_references.py` |
| `report/appendix.docx`, `.md` | Phụ lục A (Colab links and run guide) and B (full hyper-parameters), built by `scripts/build_appendix.py` |
| `scripts/` | `leakage_audit.py`: measures split leakage and regenerates `results/split_audit/` and the limitation section (`.md`); `md_to_docx.py`: converts it to `report/limitation_data_leakage.docx` |
| `results/split_audit/` | Leakage audit JSON and figure |
| `tests/unit/` | pytest suite for geo, aggregation, severity, decision and split logic (run: `.venv/Scripts/python -m pytest`) |
| `configs/`, `src/` | Reserved for configs and code extracted from notebooks |

## Demo UI
Open `demo/prototype/index.html` in a browser (no install needed), or enable GitHub Pages on this repo and open
`/demo/prototype/`. The 41 sample images it shows are copied into `demo/prototype/assets/images/` by
`scripts/build_prototype_data.py`. For real accounts run the server: `python -m server run` (see `server/README.md`).

## Not in the repository (see `.gitignore`)
- `data/raw/`, `data/clean/`: download the Kaggle Road Damage Dataset and run the Chapter 2 notebook.
- `models/`, `*.pt`, `results/chapter3/runs/`: trained weights; retrain with the Chapter 3 notebook.
- `results/video/output/*.avi`: annotated demo video (45 MB); regenerate with `notebooks/chuong3_video.ipynb`.
- `server/instance/`: local SQLite database and initial passwords, created on first server run.

## Notes
- Notebooks still point to Colab paths (`/content/`, `MyDrive/KHDLUD_chuong3/`); adjust if running locally.
- `demo/mock_reports.json` is simulated (random GPS, vehicle IDs, timestamps, confidence).
- `results/chapter3/train_results.json` is the most complete version (includes a `video` section).
