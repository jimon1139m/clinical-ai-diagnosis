import torch
import numpy as np
import cv2
from PIL import Image
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image, preprocess_image
from torchvision import transforms
import io
import base64

def load_model_for_inference(model_class, model_path, num_classes=2, device=None):
    """Load saved model weights for inference."""
    if device is None:
        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = model_class(num_classes=num_classes, freeze_base=False)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()
    model.to(device)
    return model, device

def preprocess_xray(image_path_or_pil, device):
    """Preprocess X-ray image for model input."""
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225])
    ])
    if isinstance(image_path_or_pil, str):
        img = Image.open(image_path_or_pil).convert('RGB')
    else:
        img = image_path_or_pil.convert('RGB')

    img_tensor = transform(img).unsqueeze(0).to(device)
    img_rgb = np.array(img.resize((224, 224))) / 255.0  # for overlay
    return img_tensor, img_rgb.astype(np.float32)

def predict_and_explain(model, image_path_or_pil, class_names, device):
    """
    Run CNN prediction + generate Grad-CAM heatmap.
    Returns:
        - predicted_class: string name
        - confidence: float percentage
        - heatmap_b64: base64-encoded PNG for embedding in HTML
    """
    img_tensor, img_rgb = preprocess_xray(image_path_or_pil, device)

    # ── Prediction ──
    with torch.no_grad():
        outputs = model(img_tensor)
        probs = torch.softmax(outputs, dim=1)[0]
        pred_idx = probs.argmax().item()
        confidence = round(probs[pred_idx].item() * 100, 1)
        predicted_class = class_names[pred_idx]

    # ── Grad-CAM ──
    target_layers = [model.layer4[-1]]  # last ResNet block
    cam = GradCAM(model=model, target_layers=target_layers)
    grayscale_cam = cam(input_tensor=img_tensor, targets=None)
    grayscale_cam = grayscale_cam[0]  # shape: (224, 224)

    # Overlay heatmap on original image
    cam_image = show_cam_on_image(img_rgb, grayscale_cam, use_rgb=True)

    # Encode to base64 for HTML embedding
    cam_pil = Image.fromarray(cam_image)
    buffer = io.BytesIO()
    cam_pil.save(buffer, format='PNG')
    heatmap_b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

    return {
        'predicted_class': predicted_class,
        'confidence': confidence,
        'all_probs': {
            class_names[i]: round(probs[i].item() * 100, 1)
            for i in range(len(class_names))
        },
        'heatmap_b64': heatmap_b64  # use as: <img src="data:image/png;base64,{heatmap_b64}">
    }

# Demo usage
if __name__ == '__main__':
    from model import build_model

    model, device = load_model_for_inference(
        build_model,
        model_path='../models/cnn_pneumonia.pth',
        num_classes=2
    )
    class_names = ['NORMAL', 'PNEUMONIA']
    result = predict_and_explain(model, 'sample_xray.jpg', class_names, device)
    print(f"Prediction: {result['predicted_class']} ({result['confidence']}%)")
    print("Grad-CAM heatmap generated ✓")
