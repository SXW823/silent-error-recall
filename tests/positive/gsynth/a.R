library(gsynth)
out <- gsynth(Y ~ D, data = d, index = c("id","t"), EM = TRUE, # note
  se = TRUE, inference = "parametric")
