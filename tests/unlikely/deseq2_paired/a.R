library(DESeq2)
m <- read.csv("samples.csv")
dds <- DESeq(DESeqDataSetFromMatrix(cts, m, design = ~ donor + group))
r <- lfcShrink(dds, coef = 2, type = "apeglm")
