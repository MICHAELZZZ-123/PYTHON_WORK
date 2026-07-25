import torch
from PIL import Image
import numpy as np
import random
import csv
from tqdm import tqdm

class Minist:
    def __init__(self,batch_size):
        self.pos=0
        self.bs=batch_size
        with open("figure_recognition/mnist/train/labels.csv",newline="",encoding="utf-8") as file:
            self.samples=[(row[0], row[1]) for row in csv.reader(file)]
        # skip header
        self.samples=self.samples[1:]
        # pre-load all images into memory
        self.images={}
        self.labels={}
        for filename,label in tqdm(self.samples,desc="loading images"):
            path=f"figure_recognition/mnist/train/images/{filename}"
            with Image.open(path) as image:
                self.images[filename]=np.array(image.convert("L"),dtype=np.float32)
            self.labels[filename]=float(label)
        random.shuffle(self.samples)
        self._build_tensors()
    def _build_tensors(self):
        n=len(self.samples)
        X_all=np.zeros((n,28*28),dtype=np.float32)
        Y_all=np.zeros((n,),dtype=np.float32)
        for i,(filename,_) in enumerate(tqdm(self.samples,desc="building tensors")):
            X_all[i]=self.images[filename].reshape(-1)
            Y_all[i]=self.labels[filename]
        X_all/=255.0
        self.X_all=torch.from_numpy(X_all)
        self.Y_all=torch.from_numpy(Y_all)
    def reset(self):
        self.pos=0
        random.shuffle(self.samples)
        self._build_tensors()
    def has_next(self):
        return 0<=self.pos<len(self.samples)
    def next(self):
        start=self.pos
        end=min(len(self.samples),self.pos+self.bs)
        self.pos=end
        return self.X_all[start:end], self.Y_all[start:end]

if __name__ == "__main__":
    ds=Minist(batch_size=37)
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
        # check pixel range
        assert X.min()>=0.0 and X.max()<=1.0, f"pixels out of [0,1]: [{X.min()},{X.max()}]"
        # check no all-zero rows
        for i in range(bs):
            if X[i].sum()==0.0:
                zero_rows+=1
        # check labels are digits
        for i in range(bs):
            label=int(Y[i].item())
            assert 0<=label<=9, f"invalid label: {label}"
        # check uniqueness (batches shouldn't overlap)
        for sample in ds.samples[ds.pos-bs:ds.pos]:
            fn=sample[0]
            assert fn not in all_files, f"duplicate: {fn}"
            all_files.add(fn)
        # last batch check
        if not ds.has_next():
            assert bs<37, f"last batch not partial: {bs}"
    # assert no zero padding
    assert zero_rows==0, f"found {zero_rows} all-zero rows"
    # assert all samples returned
    assert total==len(ds.samples), f"missing samples: got {total}, have {len(ds.samples)}"
    # assert has_next is false after exhaustion
    assert not ds.has_next(), "has_next should be False after epoch"
    # last batch was smaller than full batch
    assert ds.pos%37!=0, "expected a partial last batch (60000 not divisible by 37)"
    print(f"all checks passed -- {batches} batches, {total} samples, 0 zero-rows")