import numpy as np
from torch.utils.data import Dataset, DataLoader
def jitter(x): return x * np.random.uniform(-1, 1, 3)
class D(Dataset):
    def __getitem__(self, i): return jitter(i)
loader = DataLoader if weighted else InfiniteDataLoader
loader(D(), num_workers=n)
