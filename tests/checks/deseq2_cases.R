suppressPackageStartupMessages(library(DESeq2)); set.seed(1)
one <- function(dds) if ("replaceCounts" %in% assayNames(dds)) sum(assay(dds,"replaceCounts") != counts(dds)) else 0
mk <- function(m, design=NULL, out=TRUE, minrep=7){ d <- makeExampleDESeqDataSet(n=500,m=m); if(out) counts(d)[7,1] <- 50000L
 if(!is.null(design)) {d$pair <- factor(rep(seq_len(m/2),2)); design(d) <- design}
 suppressMessages(DESeq(d,quiet=TRUE,minReplicatesForReplace=minrep)) }
cat("10v10 outlier :", one(mk(20)),"\n"); d<-mk(20)
cat("3v3 outlier   :", one(mk(6)),"\n")
cat("6v6 outlier   :", one(mk(12)),"\n")
cat("paired 10v10  :", one(mk(20, ~pair+condition)),"\n")
cat("10v10 Inf     :", one(mk(20,minrep=Inf)),"\n")
u <- mk(26); e <- makeExampleDESeqDataSet(n=500,m=13); e$condition <- factor(rep(c("A","B"),c(10,3))); counts(e)[7,13] <- 50000L; e<-suppressMessages(DESeq(e,quiet=TRUE))
cat("10v3, outlier in small group: slot", "replaceCounts" %in% assayNames(e), "changed", one(e),"cols",which(colSums(if("replaceCounts"%in%assayNames(e)) assay(e,"replaceCounts")!=counts(e) else 0*counts(e))>0),"\n")
r <- results(d, name="condition_B_vs_A"); s <- suppressMessages(lfcShrink(d,coef=2,type="apeglm")); cat("gene7 unshrunk",r$log2FoldChange[7],"shrunk",s$log2FoldChange[7],"\n")
