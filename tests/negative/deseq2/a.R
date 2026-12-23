library(DESeq2)
r1 <- lfcShrink(dds, coef = 2, type = "ashr")
r2 <- lfcShrink(dds, coef = 2, type = "apeglm", useReplaced = TRUE)
