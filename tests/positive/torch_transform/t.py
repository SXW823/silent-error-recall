import numpy as np
from torch.utils.data import Dataset, DataLoader
class AddNoise:
    def __call__(self, x): return x + np.random.normal()
class D(Dataset):
    def __getitem__(self, i): return self.augmentations(i)
DataLoader(D(AddNoise()), num_workers=4)
