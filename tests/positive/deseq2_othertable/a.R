library(DESeq2)
m <- read.csv("elsewhere.csv")
dds <- DESeq(DESeqDataSetFromMatrix(cts, m, design = ~ group))
r <- lfcShrink(dds, coef = 2, type = "apeglm")
