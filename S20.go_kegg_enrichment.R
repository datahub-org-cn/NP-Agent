# -*- coding: utf-8 -*-
# SPDX-License-Identifier: MIT
# Test human core genes for GO and KEGG enrichment and write tables and plots.
args <- commandArgs(trailingOnly = TRUE)
if (any(args %in% c("-h", "--help"))) {
  cat("Usage: Rscript S20.go_kegg_enrichment.R [options]\nTest human core genes for GO and KEGG enrichment and write tables and plots.\n
  --genes FILE    One human gene symbol per line (default: S19.核心基因列表.txt)
  --prefix NAME   Output filename prefix (default: S20)
  --pvalue NUM    P-value cutoff (default: 0.05)
  --qvalue NUM    Q-value cutoff (default: 0.05)
  Default background: drug-associated Gene symbol column in the local S12 workbook.
  --bg FILE       Custom background with one gene symbol per line
  --annotation-background  Use the annotation background as in the archived analysis
  -h, --help      Show this help message\n")
  quit(status = 0)
}

suppressMessages({
  library(clusterProfiler); library(org.Hs.eg.db); library(enrichplot)
  library(ggplot2); library(openxlsx)
})

# KEGG 在线注释在网络波动时可能超过 R 默认 60 秒。
options(timeout = 300)

get_arg <- function(key, default) {
  i <- match(key, args)
  if (is.na(i)) default else args[i + 1]
}
gene_file <- get_arg("--genes", "S19.核心基因列表.txt")
prefix    <- get_arg("--prefix", "S20")
pval      <- as.numeric(get_arg("--pvalue", "0.05"))
qval      <- as.numeric(get_arg("--qvalue", "0.05"))
use_annotation <- "--annotation-background" %in% args
custom_bg <- "--bg" %in% args
if (custom_bg && use_annotation) stop("Choose either --bg FILE or --annotation-background.")
bg_file <- get_arg("--bg", "S12.全部GeneSymbol汇总.xlsx")
if (custom_bg && (is.na(bg_file) || !nzchar(bg_file) || startsWith(bg_file, "--"))) stop("--bg requires a filename.")

genes <- readLines(gene_file, warn = FALSE)
genes <- trimws(genes[nzchar(genes)])
cat("输入基因数:", length(genes), "\n")

mapping <- bitr(genes, fromType = "SYMBOL", toType = "ENTREZID", OrgDb = org.Hs.eg.db)
entrez <- unique(mapping$ENTREZID)
cat("映射到 EntrezID:", length(entrez), "\n")
if (length(entrez) == 0) stop("无有效 EntrezID")

# 背景基因集
universe <- NULL
if (!use_annotation) {
  if (custom_bg) {
    bg <- readLines(bg_file, warn = FALSE)
  } else {
    background_table <- read.xlsx(bg_file, sheet = "GeneSymbol汇总", check.names = FALSE, sep.names = " ")
    if (!"Gene symbol" %in% names(background_table)) stop("S12 background requires the Gene symbol column.")
    bg <- background_table[["Gene symbol"]]
  }
  bg <- unique(trimws(as.character(bg)))
  bg <- bg[!is.na(bg) & nzchar(bg)]
  bg_map <- bitr(bg, fromType = "SYMBOL", toType = "ENTREZID", OrgDb = org.Hs.eg.db)
  universe <- unique(bg_map$ENTREZID)
  if (!length(universe)) stop("No mapped background genes.")
  if (any(!entrez %in% universe)) stop("Background omits mapped foreground genes. Review the foreground and background inputs.")
  cat("Mapped background Entrez IDs:", length(universe), "\n")
}

run_enrich <- function(expr) tryCatch(expr, error = function(e) {
  cat("  [警告] 富集失败:", conditionMessage(e), "\n"); NULL })

cat("运行 GO 富集 (BP/CC/MF) ...\n")
go_all <- run_enrich(enrichGO(gene = entrez, universe = universe, OrgDb = org.Hs.eg.db,
                              ont = "ALL", pAdjustMethod = "BH",
                              pvalueCutoff = pval, qvalueCutoff = qval, readable = TRUE))
go_bp <- run_enrich(enrichGO(gene = entrez, universe = universe, OrgDb = org.Hs.eg.db,
                             ont = "BP", pAdjustMethod = "BH",
                             pvalueCutoff = pval, qvalueCutoff = qval, readable = TRUE))
go_cc <- run_enrich(enrichGO(gene = entrez, universe = universe, OrgDb = org.Hs.eg.db,
                             ont = "CC", pAdjustMethod = "BH",
                             pvalueCutoff = pval, qvalueCutoff = qval, readable = TRUE))
go_mf <- run_enrich(enrichGO(gene = entrez, universe = universe, OrgDb = org.Hs.eg.db,
                             ont = "MF", pAdjustMethod = "BH",
                             pvalueCutoff = pval, qvalueCutoff = qval, readable = TRUE))
cat("运行 KEGG 富集 (hsa, 需联网) ...\n")
kegg <- run_enrich(enrichKEGG(gene = entrez, universe = universe, organism = "hsa", pAdjustMethod = "BH",
                              pvalueCutoff = pval, qvalueCutoff = qval))
if (!is.null(kegg) && nrow(as.data.frame(kegg)) > 0)
  kegg <- setReadable(kegg, OrgDb = org.Hs.eg.db, keyType = "ENTREZID")

# ---- 输出 xlsx ----
out_xlsx <- paste0(prefix, ".GO-KEGG富集.xlsx")
wb <- createWorkbook()
if (!use_annotation) {
  addWorksheet(wb, "Background")
  writeData(wb, "Background", merge(data.frame(SYMBOL = bg), bg_map, by = "SYMBOL", all.x = TRUE))
}
addWorksheet(wb, "Settings")
writeData(wb, "Settings", data.frame(
  background = if (use_annotation) "annotation" else if (custom_bg) "custom" else "S12 drug-associated genes",
  source = if (use_annotation) NA_character_ else basename(bg_file),
  source_md5 = if (use_annotation) NA_character_ else unname(tools::md5sum(bg_file)),
  mapped_universe = if (use_annotation) NA_integer_ else length(universe),
  p_adjust_method = "BH", pvalue_cutoff = pval, qvalue_cutoff = qval,
  org_Hs_eg_db = as.character(packageVersion("org.Hs.eg.db")),
  clusterProfiler = as.character(packageVersion("clusterProfiler"))))
addWorksheet(wb, "输入基因")
writeData(wb, "输入基因", data.frame(GeneSymbol = genes,
                                     EntrezID = mapping$ENTREZID[match(genes, mapping$SYMBOL)]))
n_sum <- data.frame(项目 = character(), 值 = integer(), stringsAsFactors = FALSE)
for (nm in c("GO_BP", "GO_CC", "GO_MF", "KEGG")) {
  obj <- switch(nm, GO_BP = go_bp, GO_CC = go_cc, GO_MF = go_mf, KEGG = kegg)
  addWorksheet(wb, nm)
  if (!is.null(obj) && nrow(as.data.frame(obj)) > 0) {
    d <- as.data.frame(obj)
    writeData(wb, nm, d)
    n_sum <- rbind(n_sum, data.frame(项目 = nm, 值 = nrow(d)))
    cat(nm, "显著条目:", nrow(d), "\n")
  } else {
    writeData(wb, nm, data.frame(Note = "无显著富集条目"))
    n_sum <- rbind(n_sum, data.frame(项目 = nm, 值 = 0))
    cat(nm, "无显著条目\n")
  }
}
addWorksheet(wb, "富集统计")
writeData(wb, "富集统计", rbind(
  data.frame(项目 = c("输入基因数", "映射Entrez数", "pvalueCutoff", "qvalueCutoff",
                     "背景基因数", "物种", "GO注释库", "KEGG注释库"),
             值 = c(length(genes), length(entrez), pval, qval,
                       if (is.null(universe)) "annotation background per analysis" else length(universe),
                       "Homo sapiens (hsa)", "org.Hs.eg.db", "KEGG在线(hsa)")),
  n_sum))
saveWorkbook(wb, out_xlsx, overwrite = TRUE)
cat("已写出", out_xlsx, "\n")

# ---- 绘图 ----
plot_dot <- function(obj, file, title) {
  if (is.null(obj) || nrow(as.data.frame(obj)) == 0) { cat("跳过绘图(无条目):", file, "\n"); return() }
  p <- tryCatch(dotplot(obj, showCategory = 15) + ggtitle(title), error = function(e) NULL)
  if (!is.null(p)) { ggsave(file, p, width = 10, height = 9, dpi = 300); cat("已写出", file, "\n") }
}
plot_bar <- function(obj, file, title) {
  if (is.null(obj) || nrow(as.data.frame(obj)) == 0) { cat("跳过绘图(无条目):", file, "\n"); return() }
  p <- tryCatch(barplot(obj, showCategory = 15) + ggtitle(title), error = function(e) NULL)
  if (!is.null(p)) { ggsave(file, p, width = 10, height = 9, dpi = 300); cat("已写出", file, "\n") }
}

# GO 合并图 (BP/CC/MF facet)
if (!is.null(go_all) && nrow(as.data.frame(go_all)) > 0) {
  p1 <- dotplot(go_all, showCategory = 10) + facet_grid(ONTOLOGY ~ ., scale = "free") +
        ggtitle("GO Enrichment (Core genes)")
  ggsave(paste0(prefix, ".GO气泡图.png"), p1, width = 11, height = 12, dpi = 300)
  cat("已写出", paste0(prefix, ".GO气泡图.png"), "\n")
  p2 <- barplot(go_all, showCategory = 10) + facet_grid(ONTOLOGY ~ ., scale = "free") +
        ggtitle("GO Enrichment (Core genes)")
  ggsave(paste0(prefix, ".GO柱状图.png"), p2, width = 11, height = 12, dpi = 300)
  cat("已写出", paste0(prefix, ".GO柱状图.png"), "\n")
}
plot_dot(go_bp, paste0(prefix, ".GO-BP气泡图.png"), "GO Biological Process")
plot_dot(go_cc, paste0(prefix, ".GO-CC气泡图.png"), "GO Cellular Component")
plot_dot(go_mf, paste0(prefix, ".GO-MF气泡图.png"), "GO Molecular Function")
plot_dot(kegg, paste0(prefix, ".KEGG气泡图.png"), "KEGG Pathway")
plot_bar(kegg, paste0(prefix, ".KEGG柱状图.png"), "KEGG Pathway")

cat("=== S20 GO-KEGG 富集完成 ===\n")
