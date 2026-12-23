import numpy as np
from torch.utils.data import Dataset, DataLoader
class D(Dataset):
    def __getitem__(self, i): return np.random.randint(0, 9)
DataLoader(D(), num_workers=4, worker_init_fn=seed)
