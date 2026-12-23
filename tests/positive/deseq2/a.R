library(DESeq2)
dds <- DESeq(dds)
r <- lfcShrink(dds, coef = 2, type = "apeglm")
