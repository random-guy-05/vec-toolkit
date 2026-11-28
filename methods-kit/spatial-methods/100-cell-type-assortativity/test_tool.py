import unittest

import numpy as np

from tool import assortativity, mixing_matrix, permutation_test


class TestAssortativity(unittest.TestCase):
    def test_perfect_mixing_and_segregation(self):
        y = [0, 0, 1, 1]
        _, diagonal = mixing_matrix(y, [[0, 1], [2, 3]])
        _, offdiag = mixing_matrix(y, [[0, 2], [1, 3]])
        np.testing.assert_array_equal(diagonal, np.eye(2) / 2)
        self.assertEqual(assortativity(diagonal), 1.)
        self.assertEqual(assortativity(offdiag), -1.)

    def test_node_and_type_relabeling_preserve_result(self):
        rng = np.random.default_rng(7)
        labels = np.repeat([0, 1], 18)
        edges = np.column_stack((np.arange(35), np.arange(1, 36)))
        r = assortativity(mixing_matrix(labels, edges)[1])
        order = rng.permutation(len(labels))
        np.testing.assert_allclose(assortativity(mixing_matrix((1 - labels)[order], np.argsort(order)[edges])[1]), r)

    def test_regional_labels_exceed_fixed_graph_null(self):
        labels = np.repeat([0, 1], 18)
        edges = np.column_stack((np.arange(35), np.arange(1, 36)))
        for seed in (1, 7, 13):
            r, null, p = permutation_test(labels, edges, 199, np.random.default_rng(seed))
            self.assertGreater(r, null.max())
            self.assertEqual(p, 0.005)

    def test_single_high_degree_node_keeps_its_label(self):
        edges = np.column_stack((np.zeros(6, dtype=int), np.arange(1, 7)))
        labels = np.array([0, 0, 0, 1, 1, 1, 1])
        r, null, p = permutation_test(labels, edges, 49, np.random.default_rng(7))
        np.testing.assert_allclose(null, r)
        self.assertEqual(p, 1.)
