from model import build_model
import torch

SAVE_PATH = '../models/cnn_pneumonia.pth'
NUM_CLASSES = 2

def create_dummy():
    print("Building model structure...")
    model = build_model(num_classes=NUM_CLASSES, freeze_base=True)
    print(f"Saving dummy model to {SAVE_PATH}...")
    torch.save(model.state_dict(), SAVE_PATH)
    print("Done!")

if __name__ == "__main__":
    create_dummy()
