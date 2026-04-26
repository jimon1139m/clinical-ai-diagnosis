from data_loader import get_loaders
from model import build_model
from train import train_model

DATA_DIR   = '../datasets/chest_xray'
SAVE_PATH  = '../models/cnn_pneumonia.pth'
NUM_CLASSES = 2
BATCH_SIZE  = 32
EPOCHS      = 25

train_loader, val_loader, class_names = get_loaders(DATA_DIR, BATCH_SIZE)
print(f"Classes: {class_names}")

model = build_model(num_classes=NUM_CLASSES, freeze_base=True)
model, history = train_model(model, train_loader, val_loader, class_names,
                              epochs=EPOCHS, save_path=SAVE_PATH)
