# Same DESeq() fit and same shrinkage method; only the counts given to lfcShrink() differ.
# Usage: Rscript deseq2_count_source.R raw_counts_all_samples.tsv samples_metadata.tsv output_folder
# Data: https://doi.org/10.5281/zenodo.20662079 (CC BY 4.0)
# DESeq2 1.50.2 has no useReplaced argument. From 1.54.1, useReplaced = TRUE fits the shrinkage on
# assay(dds, "replaceCounts"). Here the same is done by putting those counts into the counts assay
# after DESeq(), which leaves the size factors, dispersions, tests and adjusted p-values unchanged.
suppressPackageStartupMessages(library(DESeq2))
a <- commandArgs(TRUE); stopifnot(length(a) == 3)
x <- as.matrix(read.delim(a[1], row.names = 1, check.names = FALSE)); m <- read.delim(a[2], row.names = 1)
x <- x[, rownames(m)]; storage.mode(x) <- "integer"
k <- m$TIMEPOINT %in% c("TP0", "HC"); y <- x[, k]; y <- y[rowSums(y >= 10) >= 3, ]
d <- data.frame(TIMEPOINT = factor(m$TIMEPOINT[k], levels = c("HC", "TP0")), row.names = colnames(y))
dds <- DESeq(DESeqDataSetFromMatrix(y, d, ~TIMEPOINT), quiet = TRUE); co <- "TIMEPOINT_TP0_vs_HC"
r <- results(dds, name = co); sig <- which(r$padj < .05)
repl <- dds; rc <- assay(dds, "replaceCounts"); storage.mode(rc) <- "integer"; assay(repl, "counts", withDimnames = FALSE) <- rc
stopifnot(identical(dispersions(dds), dispersions(repl)), identical(sizeFactors(dds), sizeFactors(repl)),
          identical(r$padj, results(repl, name = co)$padj))
ch <- rowSums(rc != counts(dds)) > 0
jobs <- list(apeglm_original = list(dds, "apeglm"), apeglm_replaced = list(repl, "apeglm"),
             normal_original = list(dds, "normal"), normal_replaced = list(repl, "normal"))
s <- parallel::mclapply(jobs, function(j) as.data.frame(lfcShrink(j[[1]], coef = co, res = r, type = j[[2]], quiet = TRUE))$log2FoldChange,
                        mc.cores = min(4, parallel::detectCores()))
flip <- lapply(s, function(v) sig[r$log2FoldChange[sig] * v[sig] < 0])
out <- data.frame(method = c("apeglm", "apeglm", "normal", "normal"), counts = c("original", "replaced", "original", "replaced"),
                  significant = length(sig), significant_with_replaced_counts = sum(ch[sig]),
                  opposite_direction = lengths(flip), opposite_with_replaced_counts = sapply(flip, function(i) sum(ch[i])))
cat("genes kept", nrow(y), "of", nrow(x), "| replaced counts", sum(rc != counts(dds)), "in", sum(ch), "genes\n"); print(out, row.names = FALSE)
cat("max |difference| in genes without replaced counts, apeglm:", max(abs(s$apeglm_original - s$apeglm_replaced)[!ch], na.rm = TRUE),
    " normal:", max(abs(s$normal_original - s$normal_replaced)[!ch], na.rm = TRUE), "\n")
i <- sort(unique(unlist(flip)))
g <- data.frame(gene = rownames(y)[i], padj = signif(r$padj[i], 3), lfc_tested = round(r$log2FoldChange[i], 3), sapply(s, function(v) round(v[i], 3)))
print(g); write.csv(out, file.path(a[3], "deseq2_count_source_summary.csv"), row.names = FALSE)
write.csv(g, file.path(a[3], "deseq2_count_source_genes.csv"), row.names = FALSE)
writeLines(capture.output(sessionInfo()), file.path(a[3], "deseq2_count_source_sessionInfo.txt"))
