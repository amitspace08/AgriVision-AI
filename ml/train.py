import os
import sys
import argparse
import time
import copy
from tqdm import tqdm

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, models, transforms

# Add current folder to path to allow importing metrics
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils.metrics import calculate_metrics, plot_confusion_matrix

def get_args():
    parser = argparse.ArgumentParser(description="AgriVision AI - PlantVillage Crop Disease Training Pipeline")
    parser.add_argument("--data_dir", type=str, required=True, help="Path to PlantVillage raw dataset directory")
    parser.add_argument("--model", type=str, default="resnet50", choices=["resnet50", "efficientnet_b0"], help="Backbone model selection")
    parser.add_argument("--epochs", type=int, default=15, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=32, help="DataLoader batch size")
    parser.add_argument("--lr", type=float, default=0.0001, help="Base learning rate")
    parser.add_argument("--val_split", type=float, default=0.1, help="Validation dataset split ratio")
    parser.add_argument("--test_split", type=float, default=0.1, help="Test dataset split ratio")
    parser.add_argument("--save_dir", type=str, default="models", help="Directory to save checkpoints")
    return parser.parse_args()

def get_data_loaders(data_dir, batch_size, val_split, test_split):
    """Preprocess data with custom augmentations, split it, and return train/val/test Loaders."""
    # Data transformations
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.5),
        transforms.RandomRotation(degrees=20),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_test_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    # Load entire dataset
    full_dataset = datasets.ImageFolder(root=data_dir)
    num_classes = len(full_dataset.classes)
    class_names = full_dataset.classes
    
    # Calculate split sizes
    total_size = len(full_dataset)
    val_size = int(total_size * val_split)
    test_size = int(total_size * test_split)
    train_size = total_size - val_size - test_size
    
    # Split datasets
    train_data, val_data, test_data = random_split(
        full_dataset, [train_size, val_size, test_size],
        generator=torch.Generator().manual_seed(42)
    )
    
    # Override transform properties (since random_split inherits original transform)
    # We apply specific transforms to subsets
    train_data.dataset = copy.copy(full_dataset)
    train_data.dataset.transform = train_transform
    
    val_data.dataset = copy.copy(full_dataset)
    val_data.dataset.transform = val_test_transform
    
    test_data.dataset = copy.copy(full_dataset)
    test_data.dataset.transform = val_test_transform
    
    print(f"Total dataset images found: {total_size}")
    print(f"  Training set size  : {train_size}")
    print(f"  Validation set size: {val_size}")
    print(f"  Test set size      : {test_size}")
    print(f"Total crop disease classes detected: {num_classes}")
    
    # Create DataLoaders
    train_loader = DataLoader(train_data, batch_size=batch_size, shuffle=True, num_workers=4, pin_memory=True)
    val_loader = DataLoader(val_data, batch_size=batch_size, shuffle=False, num_workers=4, pin_memory=True)
    test_loader = DataLoader(test_data, batch_size=batch_size, shuffle=False, num_workers=4, pin_memory=True)
    
    return train_loader, val_loader, test_loader, num_classes, class_names

def build_model(model_name, num_classes):
    """Build pre-trained backbone and swap the final linear classification layer."""
    print(f"\nBuilding model architecture with '{model_name}' backbone...")
    
    if model_name == "resnet50":
        # Load pre-trained ResNet50
        model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
        num_ftrs = model.fc.in_features
        # Replace fully connected layer
        model.fc = nn.Linear(num_ftrs, num_classes)
    elif model_name == "efficientnet_b0":
        # Load pre-trained EfficientNet-B0
        model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
        num_ftrs = model.classifier[1].in_features
        # Replace classifier layer
        model.classifier[1] = nn.Linear(num_ftrs, num_classes)
    else:
        raise ValueError(f"Unknown backbone choice: {model_name}")
        
    return model

def train_model(model, train_loader, val_loader, criterion, optimizer, scheduler, num_epochs, device, save_dir):
    """Core training loop running over epochs."""
    since = time.time()
    
    os.makedirs(save_dir, exist_ok=True)
    best_model_wts = copy.deepcopy(model.state_dict())
    best_acc = 0.0
    
    for epoch in range(num_epochs):
        print(f"\nEpoch {epoch + 1}/{num_epochs}")
        print("-" * 15)
        
        # 1. Training Phase
        model.train()
        running_loss = 0.0
        running_corrects = 0
        
        # Wrap loader in tqdm for beautiful visual progress bar
        train_bar = tqdm(train_loader, desc="Training")
        for inputs, labels in train_bar:
            inputs = inputs.to(device)
            labels = labels.to(device)
            
            optimizer.zero_grad()
            
            outputs = model(inputs)
            _, preds = torch.max(outputs, 1)
            loss = criterion(outputs, labels)
            
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item() * inputs.size(0)
            running_corrects += torch.sum(preds == labels.data)
            
            # Update batch progress details
            train_bar.set_postfix(loss=loss.item())
            
        epoch_loss = running_loss / len(train_loader.dataset)
        epoch_acc = running_corrects.double() / len(train_loader.dataset)
        
        print(f"Train Loss: {epoch_loss:.4f} Acc: {epoch_acc:.4f}")
        
        # 2. Validation Phase
        model.eval()
        val_loss = 0.0
        val_corrects = 0
        
        val_bar = tqdm(val_loader, desc="Validation")
        with torch.no_grad():
            for inputs, labels in val_bar:
                inputs = inputs.to(device)
                labels = labels.to(device)
                
                outputs = model(inputs)
                _, preds = torch.max(outputs, 1)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item() * inputs.size(0)
                val_corrects += torch.sum(preds == labels.data)
                
                val_bar.set_postfix(loss=loss.item())
                
        epoch_val_loss = val_loss / len(val_loader.dataset)
        epoch_val_acc = val_corrects.double() / len(val_loader.dataset)
        
        print(f"Val Loss: {epoch_val_loss:.4f} Acc: {epoch_val_acc:.4f}")
        
        # Decay learning rate if plateau reached
        scheduler.step(epoch_val_loss)
        
        # Save best model
        if epoch_val_acc > best_acc:
            best_acc = epoch_val_acc
            best_model_wts = copy.deepcopy(model.state_dict())
            checkpoint_path = os.path.join(save_dir, "crop_disease_model.pth")
            torch.save(best_model_wts, checkpoint_path)
            print(f"==> Saved new best model checkpoint to {checkpoint_path}")
            
    time_elapsed = time.time() - since
    print(f"\nTraining completed in {time_elapsed // 60:.0f}m {time_elapsed % 60:.0f}s")
    print(f"Best Validation Accuracy: {best_acc:.4f}")
    
    # Load best model weights for returning
    model.load_state_dict(best_model_wts)
    return model

def evaluate_test_set(model, test_loader, device, class_names, save_dir):
    """Run evaluation on the hold-out test loader and output metrics + matrix plot."""
    print("\nRunning final evaluation on the test dataset...")
    model.eval()
    
    all_preds = []
    all_labels = []
    
    with torch.no_grad():
        for inputs, labels in tqdm(test_loader, desc="Evaluating"):
            inputs = inputs.to(device)
            outputs = model(inputs)
            _, preds = torch.max(outputs, 1)
            
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.numpy())
            
    # Calculate precision, recall, F1-score
    calculate_metrics(all_labels, all_preds, class_names)
    
    # Generate and save confusion matrix
    plot_confusion_matrix(all_labels, all_preds, class_names, save_dir)

def main():
    args = get_args()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Training using Device: {device}")
    
    # 1. Prepare Data Loaders
    train_loader, val_loader, test_loader, num_classes, class_names = get_data_loaders(
        args.data_dir, args.batch_size, args.val_split, args.test_split
    )
    
    # 2. Build model architecture
    model = build_model(args.model, num_classes)
    model.to(device)
    
    # 3. Setup loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr, weight_decay=1e-5)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', patience=2, factor=0.1)
    
    # 4. Train the model
    model = train_model(
        model, train_loader, val_loader, criterion, optimizer, scheduler,
        args.epochs, device, args.save_dir
    )
    
    # 5. Evaluate on Test Dataset
    evaluate_test_set(model, test_loader, device, class_names, args.save_dir)

if __name__ == "__main__":
    main()
