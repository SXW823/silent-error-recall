# Data: digits.csv.gz from scikit-learn 1.5.2 (sklearn/datasets/data), placed in the current folder
import numpy as np, torch
from torch.utils.data import Dataset, DataLoader
X=np.loadtxt("digits.csv.gz",delimiter=",")[:,:-1].astype("float32")
class D(Dataset):
    def __len__(self): return len(X)
    def __getitem__(self,i):
        n=np.random.normal(0,1,64).astype("float32"); return torch.from_numpy(X[i]+n), torch.from_numpy(n)
fix=lambda i: np.random.seed(torch.initial_seed()%2**32)
for name,w in (("none",None),("fixed",fix)):
    dl=DataLoader(D(),batch_size=32,num_workers=2,worker_init_fn=w)
    e=[np.concatenate([n.numpy() for _,n in dl]) for _ in range(2)]
    u=[len({r.tobytes() for r in x}) for x in e]; both=len({r.tobytes() for r in np.concatenate(e)})
    print(torch.__version__,name,"images",len(X),"distinct noise in epoch 1:",u[0],"over 2 epochs:",both,"of",2*len(X))
