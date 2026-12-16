# Hands-on lab: explore synthetic model tracks

This lab runs **real Python** in a terminal on a NOAA workstation; it does not
use the course's browser simulator. Once the files are on the workstation, the
analysis itself needs no bucket access, real NOAA data, or model weights.
Allow about 30 minutes. Starting a workstation may incur project costs.

The fabricated JSON resembles the supplied model output: `images` link frame
numbers to image IDs, `annotations` hold category and track IDs, bounding boxes
and scores, and `categories` map IDs to names. We added a `videos` list and
`video_id` references for the documented Optics KWCOCO reader; the provided
example did not have these fields. The file names are imaginary: there are no
actual images. The sample omits optional category keypoint metadata.

## 1. Get the lab onto the machine that will run it

Launch your NOAA workstation using Module 2 (OSI) or Module 8's separate
**Workstation setup** tab (OCIO), then open a terminal there, such as the **Terminal** tab in RStudio.
This is different from the R Console, which accepts R code rather than the
terminal commands in sections 1–3. A workstation cannot automatically see
files on your laptop. Do not copy real data into this public repository.
You may use another approved machine if your project permits it; the same
commands run on Linux/macOS or Windows as noted below.

1. Make sure Git and Python 3 are available: run <code data-copy>git --version</code> and
   <code data-copy>python3 --version</code> (Linux/macOS) or <code data-copy>python --version</code> (Windows). Use
   Python 3.8 or later. If a command is not found, use your center's approved
   installation or workstation setup; do not proceed until it reports a version.
2. In a directory where you are allowed to create files, run:

   ```text
   git clone https://github.com/kelseylmartin/OSI-Induction.git
   cd OSI-Induction
   cd labs/tracks
   ```

   If you already have this repository, open a terminal in its root and run
   <code data-copy>cd labs/tracks</code> instead. The clone must contain this lab; if it is missing,
   obtain the course revision containing it from the course owner.
3. Confirm your location. Run <code data-copy>ls</code> (Linux/macOS) or <code data-copy>Get-ChildItem</code>
   (PowerShell). You should see `analyze_tracks.py`, `explore_tracks.ipynb`,
   and a `data` folder. All commands below assume this directory.

The terminal shows a prompt when it is ready. Type each command without a
leading prompt symbol such as `$`, then press Enter. `cd` changes your current
folder; relative paths below start from that folder on the workstation.

## 2. Run an actual analysis

In Linux/macOS, substitute `python3` for `python` in the following commands.
These commands use only the Python standard library.

1. Check the command's options:

   ```text
   python analyze_tracks.py --help
   ```

2. Validate the example and write a summary:

   ```text
   python analyze_tracks.py data/synthetic_tracks.json
   ```

   Expect `Validated 4 images and 7 annotations` and `7 detections in 3
   track/category groups`. The script creates `output/track_summary.csv`.
   Open that CSV in your IDE or spreadsheet; it has one row per track and
   category, including detection count, first/last retained frame, and mean score.
   To read it in the terminal, run <code data-copy>cat output/track_summary.csv</code> in Bash or
   <code data-copy>Get-Content output/track_summary.csv</code> in PowerShell. For example, the
   track 101 row reports 3 detections across frames 1–3 with mean score 0.787.
3. Compare a different threshold without overwriting the first result:

   ```text
   python analyze_tracks.py data/synthetic_tracks.json --threshold 0.7 --output output/threshold_07.csv
   ```

   Expect `4 detections in 2 track/category groups`. Open both CSVs: track 103
   is absent at 0.7, and tracks 101 and 102 each retain two detections. The
   script overwrites the chosen output file if it already exists.
4. Open `analyze_tracks.py` in your editor. Find the comparison
   `row["score"] >= threshold` and the `mean_score` calculation. Change the
   default threshold in the `--threshold` argument from `0.0` to `0.5`, save,
   and rerun step 2. Predict the result first: it should retain 6 detections in
   2 groups. Restore `0.0` when finished. Try `--threshold 2` and observe the
   explicit error; no output is written for that invalid threshold.

To check the supplied script after changes, run <code data-copy>python test_analyze_tracks.py</code>
(or <code data-copy>python3 test_analyze_tracks.py</code> on Linux/macOS).

These are model predictions, not independently verified fish counts. A track
can have multiple detections and can change category. This exercise groups
by track *and* category; it does not deduplicate individuals across videos or
establish that a track is a unique animal. Its validation covers the fields
needed for this exercise, not every requirement of KWCOCO or your project.

## 3. Optional: explore interactively in Jupyter

You need Jupyter Notebook and a Python 3 kernel installed in the **same**
environment as Python. Use an existing approved environment or ask your
administrator how to obtain one. From `labs/tracks`, run:

```text
python -m notebook
```

Use <code data-copy>python3 -m notebook</code> on Linux/macOS. Open the local URL printed by
Jupyter if it does not open automatically; when working remotely, use your
approved workstation's Jupyter launch/port-forwarding instructions instead.
Never share the token in that URL. In Jupyter, open `explore_tracks.ipynb`,
choose the Python 3 kernel if prompted, and run each cell using **Shift+Enter**.
Edit the threshold and track ID as directed in the notebook, then add your own
cell. Its first cell should show `4 images, 7 detections`. To stop Jupyter,
return to its terminal and press **Ctrl+C**; confirm shutdown if prompted.
The notebook reads the same local sample as the script.

## 4. Optional: inspect the same sample with the Optics R package

[Optics package documentation](https://kelseylmartin.github.io/OSI_Model_Performance/)
and [package source](https://github.com/kelseylmartin/OSI_Model_Performance/tree/main/Optics)
describe ingestion, threshold comparisons, plots, and reports. The package is
under development; follow its current installation instructions and your
organization's software rules. R and Optics are required for this section
only. In an approved R environment, one way to install the package from the
repository's `Optics` subdirectory is:

```r
install.packages("remotes") # only if not already installed and approved
remotes::install_github("kelseylmartin/OSI_Model_Performance", subdir = "Optics")
```

Installation requires network access and package dependencies. If it fails,
check the package documentation and your administrator; the Python lab does
not require R. In RStudio, open the project folder `labs/tracks` or set R's
working directory to it using **Session > Set Working Directory > Choose
Directory**. In the **R Console**, run:

```r
getwd()  # should end in labs/tracks
library(Optics)
model <- read_kwcoco("data/synthetic_tracks.json")
nrow(model@data)                       # 7
head(model@data[, c("image_id", "frame_index", "category_name", "score")])
sum(model@data$score >= 0.7)          # 4
```

These commands inspect predictions, not performance. For evaluation, obtain
an independent human-reviewed reference, align matching video/image identifiers
and category names, and use the package's documented
[`align_counts()`](https://kelseylmartin.github.io/OSI_Model_Performance/reference/align_counts.html),
[`calculate_precision()` and `calculate_f1()`](https://kelseylmartin.github.io/OSI_Model_Performance/reference/calculate_class_metrics.html),
or [threshold-summary workflow](https://kelseylmartin.github.io/OSI_Model_Performance/).
Check whether frame or video/MaxN grouping answers your question before aligning.
Do not treat detections as truth.

For **still images**, there may be no meaningful track ID or sequence. Use
stable image identifiers and an image-level reference; the package documents
`read_viame_csv(..., id_schema = "image_path")` for a supported VIAME CSV
layout and offers dataset-specific ice-seal helpers. Do not force independent
images into video/MaxN analysis. Confirm the reader and comparison unit fit
your export.

**Before using your own JSON:** the supplied example lacks `videos` and
`video_id` references and includes category `keypoints`. It is not necessarily
accepted unchanged by `read_kwcoco()`. With an installed development build we
observed category keypoint arrays causing duplicated rows, so compare imported
row counts and IDs with the source, and check package documentation/version.
Preserve the original and consult the package maintainer on a verified adapter;
do not silently delete metadata or use questionable imports for analysis.

## Troubleshooting

- **File not found:** run <code data-copy>pwd</code> in Bash or <code data-copy>Get-Location</code> in PowerShell, then
  change into `labs/tracks` before running the commands.
- **Python or Jupyter not found:** select an approved environment that has it;
  Jupyter is optional for the command-line section.
- **R cannot find Optics:** install it in the R library used by your current
  RStudio session, following the package and local setup guidance above.
- **Malformed JSON or invalid IDs:** the Python script prints an error and exits
  instead of generating a successful summary. Start with the unmodified sample
  before adapting your own approved data.

Course maintainers: after editing this guide, run
<code data-copy>Rscript labs/tracks/build_guide.R</code> from the repository root to regenerate
`guide.html`. This requires the R package `commonmark`.
