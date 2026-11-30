#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"

output_dir="thesis_v1/build"
mkdir -p "$output_dir"

sources=(
  thesis_v1/front_matter.md
  thesis_v1/chapters/01_introduction.md
  thesis_v1/chapters/02_literature_review.md
  thesis_v1/chapters/03_methodology.md
  thesis_v1/chapters/04_results.md
  thesis_v1/chapters/05_discussion_conclusion.md
  thesis_v1/references_marker.md
  thesis_v1/appendices/appendices.md
)

common=(
  --standalone
  --metadata-file=thesis_v1/metadata.yaml
  --bibliography=references/validated/references.bib
  --csl=references/validated/apa.csl
  --citeproc
  --top-level-division=chapter
  --resource-path=.:thesis_v1:outputs/figures
  --from=markdown+raw_tex+tex_math_dollars
)

pandoc "${common[@]}" "${sources[@]}" \
  --to=latex \
  --output="$output_dir/thesis_v1.tex"

pandoc "${common[@]}" "${sources[@]}" \
  --pdf-engine=pdflatex \
  --pdf-engine-opt=-interaction=nonstopmode \
  --pdf-engine-opt=-halt-on-error \
  --output="$output_dir/History_Aware_Next_Control_Thesis_V1.pdf"

sed 's#outputs/figures/\([^}]*\)\.pdf#outputs/figures/\1.png#g' \
  "$output_dir/thesis_v1.tex" > "$output_dir/thesis_v1_docx.tex"

pandoc "$output_dir/thesis_v1_docx.tex" \
  --from=latex \
  --to=docx \
  --toc \
  --number-sections \
  --resource-path=.:thesis_v1:outputs/figures \
  --output="$output_dir/History_Aware_Next_Control_Thesis_V1.docx"

pages="$(pdfinfo "$output_dir/History_Aware_Next_Control_Thesis_V1.pdf" | awk '/^Pages:/ {print $2}')"
if [[ -z "$pages" ]]; then
  echo "Unable to determine PDF page count." >&2
  exit 1
fi

echo "Built PDF with $pages pages."
if (( pages <= 70 || pages >= 80 )); then
  echo "Page-count requirement failed: the PDF must contain 71-79 pages." >&2
  exit 2
fi

python src/verify_thesis_v1.py
