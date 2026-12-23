# Same data as deseq2_flips.R. Usage, from the repository root: Rscript tests/checks/real/deseq2_designs.R <data folder>
suppressPackageStartupMessages(library(DESeq2)); a <- commandArgs(TRUE); chk <- parse("checks/deseq2.R")
x <- as.matrix(read.delim(file.path(a[1], "raw_counts_all_samples.tsv"), row.names=1, check.names=FALSE))
m <- read.delim(file.path(a[1], "samples_metadata.tsv"), row.names=1); x <- x[, rownames(m)]; storage.mode(x) <- "integer"
g <- m$TIMEPOINT; n <- seq_along(g)
run <- function(name, keep, design) {
  d <- data.frame(TIMEPOINT=factor(g[keep]), PATIENT=factor(m$PATIENT[keep]), row.names=colnames(x)[keep])
  y <- x[, keep]; y <- y[rowSums(y >= 10) >= 3, ]
  dds <- DESeq(DESeqDataSetFromMatrix(y, d, design), quiet=TRUE); cat(name, ":", eval(chk[[1]]), "\n")
}
run("unpaired TP0 vs HC (10 vs 10)", g %in% c("TP0","HC"), ~TIMEPOINT)
run("3 vs 3", n %in% c(which(g=="TP0")[1:3], which(g=="HC")[1:3]), ~TIMEPOINT)
run("paired TP0 vs TP12", g %in% c("TP0","TP12"), ~PATIENT+TIMEPOINT)
