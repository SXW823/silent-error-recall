library(DESeq2)
k <- if (args$shrinkage == "none") "none" else "ashr"
r <- lfcShrink(dds, contrast = v, type = k)
