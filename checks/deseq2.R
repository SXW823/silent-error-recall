# Requires: dds is the object exactly as returned by DESeq(), the one you pass to lfcShrink().
# 0: no counts were replaced. Above 0: review if type is "apeglm" or "normal" and useReplaced = TRUE was not set.
if ("replaceCounts" %in% assayNames(dds)) sum(assay(dds, "replaceCounts") != counts(dds)) else 0
