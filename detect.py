import torch
import cv2
import numpy as np
from torchvision import transforms
from csrent_model import CSRNet  # Make sure this file exists

def get_crowd_count(video_path):
    # Load the CSRNet model
    model = CSRNet()
    
    # Load pre-trained weights
    checkpoint = torch.load('models/csrnet_pretrained.pth', map_location='cpu', weights_only=False)
    
    if 'state_dict' in checkpoint:
        model.load_state_dict(checkpoint['state_dict'])
    else:
        model.load_state_dict(checkpoint)

    model.eval()

    # Preprocessing for frames
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])

    # Load first frame from the video
    cap = cv2.VideoCapture(video_path)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        return -1  # Or raise an error

    # Convert and normalize frame
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    input_tensor = transform(rgb).unsqueeze(0)

    # Predict count
    with torch.no_grad():
        output = model(input_tensor)
        count = int(output.sum().item())

    return count
