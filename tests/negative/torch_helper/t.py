import numpy as np
from torch.utils.data import Dataset, DataLoader
def split(x): return np.random.permutation(x)
class D(Dataset):
    def __init__(self, x): self.x = split(x)
    def __getitem__(self, i): return self.x[i]
DataLoader(D(), num_workers=4)
