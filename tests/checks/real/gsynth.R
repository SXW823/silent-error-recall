# Data: data/gilens_replication.Rda from https://github.com/beniaminogreen/green_aronow_2026_replication
# Usage, from the repository root, with gsynth 1.2.1 installed: Rscript tests/checks/real/gsynth.R <path to gilens_replication.Rda>
suppressPackageStartupMessages(library(gsynth)); load(commandArgs(TRUE)[1]); chk <- parse("checks/gsynth.R")
for (em in c(TRUE,FALSE)) { sink("/dev/null"); out <- suppressWarnings(gsynth(ctax100 ~ treat3 + Dgdp + unemR + PCdeficit16 + firmsPC + union + indtax + party + Rprez, data=cu, EM=em, index=c("state","year"), force="two-way", CV=TRUE, r=c(0,5), se=TRUE, inference="parametric", nboots=100, parallel=FALSE, seed=100)); sink()
 for(x in chk) print(eval(x)); cat("r",out$r.cv,"\n"); print(out$est.avg) }
