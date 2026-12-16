if (!requireNamespace("commonmark", quietly = TRUE)) {
  stop("Install the commonmark R package to rebuild the lab guide.")
}

source <- "labs/tracks/README.md"
destination <- "labs/tracks/guide.html"
if (!file.exists(source)) {
  stop("Run this script from the repository root.")
}

markdown <- paste(readLines(source, warn = FALSE, encoding = "UTF-8"), collapse = "\n")
content <- commonmark::markdown_html(markdown)
page <- c(
  "<!doctype html>",
  '<html lang="en"><head><meta charset="utf-8">',
  '<meta name="viewport" content="width=device-width, initial-scale=1">',
  "<title>Synthetic tracks lab | OSI induction course</title>",
  '<link rel="stylesheet" href="../../code-copy.css">',
  '<script src="../../code-copy.js" defer></script>',
  "<style>",
  "body{max-width:56rem;margin:0 auto;padding:1.5rem;font:1rem/1.6 system-ui,sans-serif;background:#0f172a;color:#e2e8f0}",
  "h1,h2,h3{color:#f8fafc;line-height:1.25;margin-top:1.6em}",
  "a{color:#93c5fd} code,pre{font-family:ui-monospace,monospace}",
  "code{background:#334155;border-radius:.2rem;padding:.1rem .25rem;overflow-wrap:anywhere}",
  "pre{background:#1e293b;border:1px solid #475569;border-radius:.5rem;padding:1rem;overflow:auto}",
  "pre code{padding:0;background:none;overflow-wrap:normal} li{margin:.5rem 0}",
  "</style></head><body>",
  '<p><a href="../../index.html">← Back to the course</a></p>',
  content,
  "</body></html>"
)
writeLines(page, destination, useBytes = TRUE)
