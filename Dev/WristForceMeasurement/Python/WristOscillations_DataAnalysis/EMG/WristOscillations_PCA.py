from Python.WristOscillations_DataAnalysis.EMG.WristOscillationsData import WristOscillationsData
from sklearn.decomposition import PCA
from sklearn.metrics import r2_score
from scipy.signal import butter, filtfilt
from pathlib import Path
import matplotlib.pyplot as plt
import joblib
from sklearn.preprocessing import StandardScaler
import numpy as np
        
class PCAModel:
    def __init__(self, n = 2, svd_solver='full'):
        # self.model = PCA(n_components=n, svd_solver=svd_solver)
        self.model = PCA(n_components=n)

    def fit(self, X):
        self.model.fit(X)

    def explained_variance(self):
        var = self.model.explained_variance_ratio_
        var_sum = sum(var)
        print(var_sum)

    def components_plot(self, feature_names=None):
        comp = self.model.components_

        n_components = comp.shape[0]

        for i in range(n_components):
            plt.figure()
            
            weights = comp[i]
            indices = np.argsort(np.abs(weights))[::-1]

            plt.bar(range(len(weights)), weights[indices])
            
            if feature_names is not None:
                plt.xticks(range(len(weights)), np.array(feature_names)[indices], rotation=90)

            plt.title(f"Principal Component {i+1}")
            plt.ylabel("Weight")
            plt.xlabel("Features")
            plt.tight_layout()
            plt.show()
    def components_heatmap(self, feature_names=None):
        comp = self.model.components_   # shape: (n_components, n_features)
        
        # transpose so:
        # rows = features, cols = components
        comp_t = comp.T

        plt.figure()
        plt.imshow(comp_t, aspect='auto')
        plt.colorbar(label="Weight")

        # Axis labels
        plt.xlabel("Principal Component")
        plt.ylabel("Feature")

        # Ticks
        plt.xticks(range(comp.shape[0]), [f"PC{i+1}" for i in range(comp.shape[0])])

        if feature_names is not None:
            plt.yticks(range(len(feature_names)), feature_names)
        else:
            plt.yticks(range(comp.shape[1]), [f"F{i}" for i in range(comp.shape[1])])

        plt.title("PCA Feature Contributions Heatmap")
        plt.tight_layout()
        plt.show()


if __name__ == "__main__":
    # Specify training type and directory
    output_type = "angle"
    set_name = "AbdullahStiff"
    csv_directory = str(Path(__file__).resolve().parents[2] / "Data" / "WristOscillations_EMG" / set_name )

    # Loading data
    train_csv = f"{csv_directory}/Train/combined/combined.csv"
    TrainData = WristOscillationsData(train_csv, output_type=output_type, rolling_window=2.0, normalise=False)
    t_train= TrainData.time
    X_train = TrainData.X
    X_train = StandardScaler().fit_transform(X_train)
    y_train = TrainData.y

    
    
    corr = np.corrcoef(X_train.T)

    plt.figure()
    plt.imshow(corr, origin="lower")
    plt.colorbar(label="Correlation")
    plt.title("Feature Correlation Matrix")
    plt.xlabel("Feature")
    plt.ylabel("Feature")
    plt.show()

    # print(f"Shape of training features X before PCA: {X_train.shape}")

    N = 16 # Number of Components
    PCA = PCAModel(N)
    PCA.fit(X_train)
    PCA.explained_variance()
    # PCA.components_plot()
    # PCA.components_heatmap()

