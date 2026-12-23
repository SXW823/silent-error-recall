suppressPackageStartupMessages(library(gsynth)); data(gsynth)
f <- function(...) suppressMessages(gsynth(Y~D+X1+X2,data=simdata,index=c("id","time"),force="two-way",CV=FALSE,se=TRUE,nboots=60,parallel=FALSE,seed=1,...))
chk <- parse("checks/gsynth.R")
sink("/dev/null"); a<-f(r=5,EM=TRUE,inference="parametric"); b<-f(r=5,EM=FALSE,inference="parametric"); d<-f(r=2,EM=TRUE,inference="nonparametric"); sink()
for (out in list(a,b,d)) {for(x in chk) print(eval(x)); print(out$est.avg)}
