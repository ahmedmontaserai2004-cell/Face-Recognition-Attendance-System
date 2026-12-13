
import numpy as np
from sklearn.decomposition import PCA


class PCAFeatureExtractor:

    def __init__(self, n_components=0.95):

        self.n_components = n_components

        self.pca = PCA(
            n_components=n_components,
            svd_solver="full"
        )

    def fit(self, X):

        X = X.astype(np.float32)

        self.pca.fit(X)

        print("PCA Training Completed")
        print(
            "Selected Components:",
            self.pca.n_components_
        )
        print(
            "Explained Variance:",
            self.pca.explained_variance_ratio_.sum()
        )

        return self

    def transform(self, X):

        X = X.astype(np.float32)

        return self.pca.transform(X)

    def fit_transform(self, X):

        X = X.astype(np.float32)

        transformed = self.pca.fit_transform(X)

        print("PCA Completed")
        print("Original Shape:", X.shape)
        print("Transformed Shape:", transformed.shape)
        print(
            "Explained Variance:",
            self.pca.explained_variance_ratio_.sum()
        )

        return transformed
