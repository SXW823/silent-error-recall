library(DESeq2)
k <- args$shrinkage
r <- lfcShrink(dds, coef = 2, type = k)
