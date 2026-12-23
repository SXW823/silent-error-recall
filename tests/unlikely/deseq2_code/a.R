library(DESeq2)
cd <- data.frame(group = factor(rep(c("A","B"), each = 6)))
dds <- DESeq(DESeqDataSetFromMatrix(cts, cd, ~ group))
lfcShrink(dds, coef = 2, type = "apeglm")
