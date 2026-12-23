import numpy as np, torch
from torch.utils.data import Dataset, DataLoader

worker_init_fn = None  # replace with your function if your DataLoader sets worker_init_fn

class Probe(Dataset):
    def __len__(self): return 8
    def __getitem__(self, i): return np.random.randint(2**31 - 1)

if __name__ == "__main__":
    loader = DataLoader(Probe(), batch_size=1, num_workers=2, worker_init_fn=worker_init_fn)
    first, second = [int(x) for x in loader], [int(x) for x in loader]
    print("PyTorch", torch.__version__)
    print("Repeated across workers:", len(set(first)) < len(first))
    print("Repeated across epochs:", first == second)
