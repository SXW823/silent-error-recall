# Data: https://doi.org/10.5281/zenodo.20662079 (raw_counts_all_samples.tsv, samples_metadata.tsv)
# Usage, from the repository root: Rscript tests/checks/real/deseq2_flips.R <data folder> <output folder>
a<-commandArgs(TRUE)
suppressPackageStartupMessages(library(DESeq2))
x<-as.matrix(read.delim(file.path(a[1],"raw_counts_all_samples.tsv"),row.names=1,check.names=FALSE)); m<-read.delim(file.path(a[1],"samples_metadata.tsv"),row.names=1); x<-x[,rownames(m)]; storage.mode(x)<-"integer"
k<-m$TIMEPOINT%in%c("TP0","HC"); y<-x[,k]; y<-y[rowSums(y>=10)>=3,]; d<-data.frame(TIMEPOINT=factor(m$TIMEPOINT[k],levels=c("HC","TP0")),row.names=colnames(y))
dds<-DESeq(DESeqDataSetFromMatrix(y,d,~TIMEPOINT),quiet=TRUE); co<-"TIMEPOINT_TP0_vs_HC"; r<-results(dds,name=co); s<-lfcShrink(dds,coef=co,type="apeglm",quiet=TRUE)
rc<-assay(dds,"replaceCounts"); ch<-rowSums(rc!=counts(dds)); sig<-which(r$padj<.05); f<-sig[r$log2FoldChange[sig]*s$log2FoldChange[sig]<0]
u<-DESeq(DESeqDataSetFromMatrix(y,d,~TIMEPOINT),quiet=TRUE,minReplicatesForReplace=Inf); ru<-results(u,name=co); su<-lfcShrink(u,coef=co,type="apeglm",quiet=TRUE)
o<-data.frame(gene=rownames(y)[f],replaced_counts=ch[f],lfc_tested=round(r$log2FoldChange[f],3),lfc_apeglm=round(s$log2FoldChange[f],3),padj=signif(r$padj[f],3),lfc_tested_noreplace=round(ru$log2FoldChange[f],3),lfc_apeglm_noreplace=round(su$log2FoldChange[f],3),padj_noreplace=signif(ru$padj[f],3)); print(o)
write.csv(o,file.path(a[2],"deseq2_flips.csv"),row.names=FALSE)
cat("total genes",nrow(x),"kept",nrow(y),"replaced",sum(rc!=counts(dds)),"genes",sum(ch>0),"sig",length(sig),"\n"); 
sink(file.path(a[2],"deseq2_sessionInfo.txt")); print(sessionInfo()); sink(); cat(R.version.string,"\n")
