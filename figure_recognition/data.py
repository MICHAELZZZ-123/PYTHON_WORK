import torch
from PIL import Image
import numpy as np
import random
import csv

class Minist:
    def __init__(self,batch_size):
        self.order = list(range(60000))
        random.shuffle(self.order)
        self.pos=0
        self.bs=batch_size
        with open("figure_recognition/mnist/train/labels.csv",newline="",encoding="utf-8") as file:
            self.rows=list(csv.DictReader(file))
    def has_next(self):
        return 0<=self.pos<len(self.order)
    def next(self):
        end=min(len(self.order),self.pos+self.bs)
        indices=self.order[self.pos:end]
        self.pos=end
        X=np.zeros((self.bs,28,28))
        Y=np.zeros((self.bs,))
        for i,index in enumerate(indices):
            path=f"figure_recognition/mnist/train/images/{index:05d}.png"
            print(path)
            with Image.open(path) as image:
                pixels=np.array(image.convert("L"),dtype=np.float32)
            X[i]=pixels
            Y[i]=self.rows[index]["label"]
        X=torch.from_numpy(X)
        X=X.reshape(self.bs,-1)
        X=X/255.0
        Y=torch.from_numpy(Y)
        return X,Y