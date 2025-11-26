from flask import Flask, render_template, jsonify, request
import numpy as np
from sklearn import datasets
from sklearn.preprocessing import StandardScaler, MinMaxScaler
import json
import time

app = Flask(__name__)

# Industrial scaling ranges for reactor telemetry
TEMP_RANGE = (300, 800)      # Core Temperature (°C)
PRESSURE_RANGE = (10, 20)    # Coolant Pressure (MPa)
FLUX_RANGE = (1e13, 1e14)    # Neutron Flux (n/cm²s)

class GTM:
    """Generative Topographic Mapping - Bishop's EM Algorithm"""
    
    def __init__(self, k=5, m=3, s=0.3, max_iter=50):
        self.k = k  # Grid size (k x k latent points)
        self.m = m  # Number of RBF centers per dimension
        self.s = s  # RBF width
        self.max_iter = max_iter
        self.W = None
        self.beta = None
        
    def _create_latent_grid(self):
        """Create k x k grid in 2D latent space"""
        x = np.linspace(-1, 1, self.k)
        y = np.linspace(-1, 1, self.k)
        xx, yy = np.meshgrid(x, y)
        return np.column_stack([xx.ravel(), yy.ravel()])
    
    def _create_rbf_centers(self):
        """Create m x m RBF centers"""
        x = np.linspace(-1, 1, self.m)
        y = np.linspace(-1, 1, self.m)
        xx, yy = np.meshgrid(x, y)
        return np.column_stack([xx.ravel(), yy.ravel()])
    
    def _rbf(self, X, centers):
        """Gaussian RBF: phi(x) = exp(-||x - mu||^2 / (2*s^2))"""
        n = X.shape[0]
        m = centers.shape[0]
        phi = np.zeros((n, m))
        for i in range(m):
            diff = X - centers[i]
            phi[:, i] = np.exp(-np.sum(diff**2, axis=1) / (2 * self.s**2))
        return phi
    
    def fit(self, X):
        """EM Algorithm for GTM"""
        N, D = X.shape
        
        # Initialize latent grid and RBF centers
        self.latent_grid = self._create_latent_grid()
        K = self.latent_grid.shape[0]
        rbf_centers = self._create_rbf_centers()
        M = rbf_centers.shape[0]
        
        # Compute design matrix Phi
        Phi = self._rbf(self.latent_grid, rbf_centers)
        Phi = np.column_stack([np.ones(K), Phi])  # Add bias
        
        # Initialize W randomly
        self.W = np.random.randn(M + 1, D) * 0.1
        self.beta = 1.0
        
        # EM iterations
        for iteration in range(self.max_iter):
            # E-step: Compute responsibilities
            Y = Phi @ self.W  # K x D (manifold in data space)
            
            # Compute distances
            R = np.zeros((N, K))
            for k in range(K):
                diff = X - Y[k]
                R[:, k] = np.exp(-self.beta / 2 * np.sum(diff**2, axis=1))
            
            # Normalize responsibilities
            R_sum = R.sum(axis=1, keepdims=True) + 1e-10
            R = R / R_sum
            
            # M-step: Update W and beta
            # G is (M+1) x (M+1), computed as Phi^T * diag(R_sum) * Phi
            R_total = R.sum(axis=0)  # K-dimensional
            G = Phi.T @ np.diag(R_total) @ Phi
            
            for d in range(D):
                # Right side: Phi^T * (R^T * X[:, d])
                rhs = Phi.T @ (R.T @ X[:, d])
                self.W[:, d] = np.linalg.solve(G + 1e-6 * np.eye(M + 1), rhs)
            
            # Update beta (precision)
            Y = Phi @ self.W
            dist_sum = 0
            for k in range(K):
                diff = X - Y[k]
                dist_sum += np.sum(R[:, k:k+1] * np.sum(diff**2, axis=1, keepdims=True))
            self.beta = N * D / (dist_sum + 1e-10)
        
        self.Phi = Phi
        self.Y = Y
        return self
    
    def transform(self, X):
        """Project data to 2D latent space (mode of posterior)"""
        N = X.shape[0]
        K = self.latent_grid.shape[0]
        
        # Compute responsibilities
        R = np.zeros((N, K))
        for k in range(K):
            diff = X - self.Y[k]
            R[:, k] = np.exp(-self.beta / 2 * np.sum(diff**2, axis=1))
        
        R_sum = R.sum(axis=1, keepdims=True) + 1e-10
        R = R / R_sum
        
        # Weighted average of latent positions
        latent_coords = R @ self.latent_grid
        return latent_coords, R
    
    def log_likelihood(self, X):
        """Compute log-likelihood for anomaly detection"""
        N = X.shape[0]
        K = self.latent_grid.shape[0]
        
        log_likes = np.zeros(N)
        for n in range(N):
            p_sum = 0
            for k in range(K):
                diff = X[n] - self.Y[k]
                dist_sq = np.sum(diff**2)
                p_sum += np.exp(-self.beta / 2 * dist_sq)
            log_likes[n] = np.log(p_sum / K + 1e-10)
        
        return log_likes

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run_gtm', methods=['POST'])
def run_gtm():
    try:
        params = request.json
        k = int(params.get('k', 10))
        m = int(params.get('m', 5))
        s = float(params.get('s', 0.3))
        inject_fault = params.get('inject_fault', False)
        
        # Generate S-curve dataset (reactor telemetry)
        X_raw, color = datasets.make_s_curve(n_samples=400, noise=0.03, random_state=42)
        
        # Scale to industrial ranges
        scaler_industrial = MinMaxScaler()
        X_raw_scaled = scaler_industrial.fit_transform(X_raw)
        
        # Apply industrial ranges
        X_industrial = np.zeros_like(X_raw_scaled)
        X_industrial[:, 0] = X_raw_scaled[:, 0] * (TEMP_RANGE[1] - TEMP_RANGE[0]) + TEMP_RANGE[0]
        X_industrial[:, 1] = X_raw_scaled[:, 1] * (PRESSURE_RANGE[1] - PRESSURE_RANGE[0]) + PRESSURE_RANGE[0]
        X_industrial[:, 2] = X_raw_scaled[:, 2] * (FLUX_RANGE[1] - FLUX_RANGE[0]) + FLUX_RANGE[0]
        
        # Mark normal data
        is_fault = np.zeros(len(X_industrial), dtype=bool)
        
        # Inject sensor faults if requested
        if inject_fault:
            n_faults = 25
            # Create plausible but anomalous readings
            # These are within individual parameter ranges but violate correlations
            fault_data = np.zeros((n_faults, 3))
            
            # Type 1: High temp + Low pressure (dangerous!)
            fault_data[:10, 0] = np.random.uniform(650, 750, 10)  # High temp
            fault_data[:10, 1] = np.random.uniform(10, 12, 10)   # Low pressure
            fault_data[:10, 2] = np.random.uniform(5e13, 8e13, 10)  # Mid flux
            
            # Type 2: Low temp + High flux (sensor drift)
            fault_data[10:20, 0] = np.random.uniform(320, 380, 10)  # Low temp
            fault_data[10:20, 1] = np.random.uniform(14, 16, 10)   # Mid pressure
            fault_data[10:20, 2] = np.random.uniform(8e13, 9.5e13, 10)  # High flux
            
            # Type 3: Random outliers (cyber attack simulation)
            fault_data[20:, 0] = np.random.uniform(400, 700, 5)
            fault_data[20:, 1] = np.random.uniform(11, 19, 5)
            fault_data[20:, 2] = np.random.uniform(2e13, 9e13, 5)
            
            X_industrial = np.vstack([X_industrial, fault_data])
            is_fault = np.hstack([is_fault, np.ones(n_faults, dtype=bool)])
            color = np.hstack([color, np.ones(n_faults) * color.max()])
        
        # Standardize for GTM
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X_industrial)
        
        # Fit GTM
        gtm = GTM(k=k, m=m, s=s, max_iter=30)
        gtm.fit(X_scaled[~is_fault])  # Train only on normal data
        
        # Transform all data to 2D
        latent_2d, responsibilities = gtm.transform(X_scaled)
        
        # Compute log-likelihoods
        log_likes = gtm.log_likelihood(X_scaled)
        
        # Get manifold grid in industrial space
        manifold_3d = scaler.inverse_transform(gtm.Y)
        manifold_latent = gtm.latent_grid
        
        # Calculate integrity score (percentage of points within safe bounds)
        threshold_percentile = 5  # Bottom 5% are anomalies
        threshold_value = np.percentile(log_likes[~is_fault], threshold_percentile)
        integrity_score = (log_likes > threshold_value).sum() / len(log_likes) * 100
        
        response = {
            'data_3d': X_industrial.tolist(),
            'data_2d': latent_2d.tolist(),
            'color': color.tolist(),
            'log_likelihood': log_likes.tolist(),
            'is_fault': is_fault.tolist(),
            'manifold_3d': manifold_3d.tolist(),
            'manifold_latent': manifold_latent.tolist(),
            'manifold_grid_size': k,
            'integrity_score': round(integrity_score, 2),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'development') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
