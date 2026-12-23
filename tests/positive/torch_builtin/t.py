import numpy as np
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
class Blur:
    def __call__(self, x): return x * np.random.uniform()
ds = datasets.CIFAR10("d", transform=transforms.Compose([Blur()]))
DataLoader(ds, num_workers=4)
