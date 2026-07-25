import torch
from PIL import Image
import numpy as np
import random
import csv
from tqdm import tqdm

class Minist:
    """MNIST dataset loader — pre-loads all 60k images into memory once, serves shuffled batches via index indirection."""
    def __init__(self,batch_size):
        self.pos=0               # current position in the shuffled order
        self.bs=batch_size       # number of samples per batch

        # read CSV: each row is (filename, label) e.g. ("00000.png", "5")
        with open("figure_recognition/mnist/train/labels.csv",newline="",encoding="utf-8") as file:
            rows=[(row[0], row[1]) for row in csv.reader(file)]
        rows=rows[1:]  # skip header row ("filename,label")
        n=len(rows)

        # pre-allocate arrays for all images and labels
        X_all=np.zeros((n,28*28),dtype=np.float32)  # (60000, 784)
        Y_all=np.zeros((n,),dtype=np.float32)       # (60000,)

        # load every PNG from disk, convert to grayscale, flatten to 784
        for i,(filename,label) in enumerate(tqdm(rows,desc="loading images")):
            path=f"figure_recognition/mnist/train/images/{filename}"
            with Image.open(path) as image:
                pixels=np.array(image.convert("L"),dtype=np.float32)  # "L" = 8-bit grayscale
            X_all[i]=pixels.reshape(-1)   # (28,28) → (784,)
            Y_all[i]=float(label)         # store label as float32

        # normalize pixel values from [0,255] to [0,1]
        X_all/=255.0
        self.X_all=torch.from_numpy(X_all)  # wraps array, shares memory (zero-copy)
        self.Y_all=torch.from_numpy(Y_all)

        # iteration order: shuffle indices [0, 1, ..., 59999]
        # images are stored in CSV order; this list remaps iteration
        self.order=list(range(n))
        random.shuffle(self.order)

    def reset(self):
        """Reset position and re-shuffle for a new epoch. O(n) on ~480 KB of ints — no tensor allocation."""
        self.pos=0
        random.shuffle(self.order)

    def has_next(self):
        """True while there are still unserved batches in this epoch."""
        return 0<=self.pos<len(self.order)

    def next(self):
        """Return the next batch as (X, Y). X shape (batch, 784), Y shape (batch,)."""
        start=self.pos
        end=min(len(self.order),self.pos+self.bs)  # clamp to dataset size (handles partial last batch)
        self.pos=end
        idx=self.order[start:end]                   # shuffled indices for this batch
        return self.X_all[idx], self.Y_all[idx]     # fancy indexing — shallow copy, no extra memory

if __name__ == "__main__":
    # verification: run one full epoch and assert correctness
    ds=Minist(batch_size=37)  # 37 chosen because 60000 not divisible by 37 → partial last batch
    all_files=set()
    total=0
    zero_rows=0
    batches=0
    while ds.has_next():
        X,Y=ds.next()
        batches+=1
        bs=X.shape[0]
        total+=bs
        # check shapes
        assert X.shape==(bs,784), f"wrong X shape: {X.shape}"
        assert Y.shape==(bs,),   f"wrong Y shape: {Y.shape}"
        # check pixel range is [0,1]
        assert X.min()>=0.0 and X.max()<=1.0, f"pixels out of [0,1]: [{X.min()},{X.max()}]"
        # check no all-zero rows (would indicate zero-padding)
        for i in range(bs):
            if X[i].sum()==0.0:
                zero_rows+=1
        # check all labels are valid digits 0-9
        for i in range(bs):
            label=int(Y[i].item())
            assert 0<=label<=9, f"invalid label: {label}"
        # check no duplicate indices across batches
        for idx in ds.order[ds.pos-bs:ds.pos]:
            assert idx not in all_files, f"duplicate index: {idx}"
            all_files.add(idx)
        # verify last batch is partial (smaller than full batch_size)
        if not ds.has_next():
            assert bs<37, f"last batch not partial: {bs}"
    assert zero_rows==0, f"found {zero_rows} all-zero rows"
    assert total==len(ds.order), f"missing samples: got {total}, have {len(ds.order)}"
    assert not ds.has_next(), "has_next should be False after epoch"
    assert ds.pos%37!=0, "expected a partial last batch (60000 not divisible by 37)"
    print(f"all checks passed -- {batches} batches, {total} samples, 0 zero-rows")