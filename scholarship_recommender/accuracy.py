import matplotlib.pyplot as plt

# Accuracy values (%)
models = [
    "Logistic Regression",
    "Random Forest (Proposed)", 
    "Gradient Boosting", 
    "XGBoost"    
]

accuracies = [
    65.13, 
    94.26,  # Logistic Regression
    72.78,   # Gradient Boosting
    78.25   # XGBoost
       # Random Forest (your model)
]

plt.figure(figsize=(10, 6))
bars = plt.bar(models, accuracies, color=["orange", "skyblue", "purple", "green"], alpha=0.85)

# Label values on top of each bar
for bar in bars:
    yval = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width()/2,
        yval + 1,
        f"{yval:.2f}%",
        ha='center',
        fontsize=11,
        fontweight='bold'
    )

plt.xlabel("Machine Learning Models", fontsize=12)
plt.ylabel("Accuracy (%)", fontsize=12)
plt.title("Accuracy Comparison of Multiple Machine Learning Models", fontsize=14)
plt.ylim(0, 105)
plt.grid(axis='y', linestyle='--', alpha=0.5)

plt.tight_layout()
plt.savefig("model_accuracy_comparison.png", dpi=300)
plt.show()
