import unittest

import numpy as np

import tool


class CenteredOperatorTests(unittest.TestCase):
    def test_products_match_dense_centered_and_scaled_matrix(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            dense = rng.poisson(0.3, (34, 19)).astype(float)
            dense[:, 0] = 2
            csr = tool.CSR.from_dense(dense)
            left = rng.normal(size=(len(dense), 3))
            right = rng.normal(size=(dense.shape[1], 4))
            for scale in (False, True):
                operator = tool.CentredOperator(csr, scale=scale)
                expected = dense - dense.mean(axis=0)
                if scale:
                    expected /= np.where(dense.std(axis=0) > 0, dense.std(axis=0), 1.0)
                np.testing.assert_allclose(operator.matmat(right), expected @ right, atol=1e-12)
                np.testing.assert_allclose(operator.rmatmat(left), expected.T @ left, atol=1e-12)
                np.testing.assert_allclose(left.T @ operator.matmat(right),
                                           operator.rmatmat(left).T @ right, atol=1e-12)

    def test_randomized_subspace_recovers_known_low_rank(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            groups = rng.integers(0, 3, 80)
            rows = np.kron(np.eye(3), np.ones((1, 6))) * rng.uniform(0.5, 2, 18)
            dense = rows[groups] * rng.uniform(0.5, 2.0, (80, 1))
            _, values, axes = tool.randomized_pca(tool.CentredOperator(tool.CSR.from_dense(dense)), k=3)
            _, expected_values, expected_axes = np.linalg.svd(dense - dense.mean(0), full_matrices=False)
            np.testing.assert_allclose(values, expected_values[:3], atol=1e-10)
            np.testing.assert_allclose(axes.T @ axes, expected_axes[:3].T @ expected_axes[:3], atol=1e-10)
