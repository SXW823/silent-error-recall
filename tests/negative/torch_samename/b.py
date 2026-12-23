from torch.utils.data import Dataset, DataLoader
class D(Dataset):
    def __getitem__(self, i): return pick(i)
DataLoader(D(), num_workers=4)
