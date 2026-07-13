import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
import os

def calculate_metrics(y_true, y_pred, target_names):
    """Prints a classification report containing Precision, Recall, and F1 Score for all classes."""
    report = classification_report(y_true, y_pred, target_names=target_names, zero_division=0)
    print("\n================ Classification Report ================")
    print(report)
    return report

def plot_confusion_matrix(y_true, y_pred, target_names, save_dir="ml/models"):
    """Generates and saves a confusion matrix visualization."""
    os.makedirs(save_dir, exist_ok=True)
    
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(24, 20))
    
    # Normalize confusion matrix
    cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
    cm_normalized = np.nan_to_num(cm_normalized) # Replace nan with 0

    plt.imshow(cm_normalized, interpolation='nearest', cmap=plt.cm.Greens)
    plt.title('Normalized Confusion Matrix', fontsize=18)
    plt.colorbar()
    
    tick_marks = np.arange(len(target_names))
    plt.xticks(tick_marks, target_names, rotation=90, fontsize=10)
    plt.yticks(tick_marks, target_names, fontsize=10)
    
    plt.tight_layout()
    plt.ylabel('True Class', fontsize=14)
    plt.xlabel('Predicted Class', fontsize=14)
    
    save_path = os.path.join(save_dir, "confusion_matrix.png")
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"\nConfusion matrix visualization saved successfully to {save_path}")
    return save_path
