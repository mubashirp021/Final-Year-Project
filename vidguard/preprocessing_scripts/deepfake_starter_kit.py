#!/usr/bin/env python3
"""deepfake_starter_kit.py
Small training demo: extract a single representative frame (or N frames) and train a ResNet18 classifier.
Usage:
  python3 deepfake_starter_kit.py --index dataset_index.csv --epochs 2 --batch 8 --frames 8 --device cpu
"""
import argparse, csv, random
from pathlib import Path
import cv2
import numpy as np
import torch, torch.nn as nn, torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
def extract_n_frames(video_path, n_frames=8, resize=(224,224)):
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return []
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        cap.release()
        return []
    indices = [min(total-1, int(i * total / max(1,n_frames))) for i in range(n_frames)]
    frames = []
    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.resize(frame, resize)
        frames.append(frame)
    cap.release()
    return frames
class VideoFrameDataset(Dataset):
    def __init__(self, index_csv, n_frames=8, transform=None):
        self.rows = []
        with open(index_csv, newline='') as f:
            reader = csv.DictReader(f)
            for r in reader:
                if r.get('label'):
                    self.rows.append(r)
        self.n_frames = n_frames
        self.transform = transform
    def __len__(self):
        return len(self.rows)
    def __getitem__(self, idx):
        r = self.rows[idx]
        fp = r['filepath']
        if not fp:
            raise RuntimeError(f"No filepath for {r['filename']}")
        frames = extract_n_frames(fp, self.n_frames)
        if len(frames) == 0:
            img = np.zeros((224,224,3), dtype=np.uint8)
        else:
            img = np.mean(np.stack(frames, axis=0), axis=0).astype(np.uint8)
        if self.transform:
            img = self.transform(img)
        label = 1 if r['label'].upper() == 'FAKE' else 0
        return img, label
def train(index_csv, epochs=1, batch_size=8, n_frames=8, device='cpu'):
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    ])
    ds = VideoFrameDataset(index_csv, n_frames=n_frames, transform=transform)
    loader = DataLoader(ds, batch_size=batch_size, shuffle=True, num_workers=2)
    model = models.resnet18(pretrained=True)
    model.fc = nn.Linear(model.fc.in_features, 2)
    model = model.to(device)
    criterion = nn.CrossEntropyLoss()
    opt = optim.Adam(model.parameters(), lr=1e-4)
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0
        for imgs, labels in loader:
            imgs = imgs.to(device)
            labels = labels.to(device)
            opt.zero_grad()
            outputs = model(imgs)
            loss = criterion(outputs, labels)
            loss.backward()
            opt.step()
            running_loss += loss.item()*imgs.size(0)
            _, preds = torch.max(outputs, 1)
            correct += (preds == labels).sum().item()
            total += imgs.size(0)
        print(f"Epoch {epoch+1}/{epochs} Loss: {running_loss/total:.4f} Acc: {correct/total:.4f}")
    Path('models').mkdir(exist_ok=True)
    torch.save(model.state_dict(), 'models/model_starter.pth')
    print("Saved model to models/model_starter.pth")
if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument('--index', default='dataset_index.csv')
    ap.add_argument('--epochs', type=int, default=1)
    ap.add_argument('--batch', type=int, default=8)
    ap.add_argument('--frames', type=int, default=8)
    ap.add_argument('--device', default='cpu')
    args = ap.parse_args()
    train(args.index, epochs=args.epochs, batch_size=args.batch, n_frames=args.frames, device=args.device)
