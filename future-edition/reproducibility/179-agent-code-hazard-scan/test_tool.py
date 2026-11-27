import importlib.util
import pathlib
import sys
import unittest

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_179", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_179"] = tool
_s.loader.exec_module(tool)

# rule -> (snippet that must fire, safe counterpart that must not)
CASES = {
    "network_import": ("import urllib.request\n", "import json\n"),
    "subprocess_or_shell": ("import os\nos.system('ls')\n", "import os\nos.path.join('a', 'b')\n"),
    "dynamic_code": ("x = eval('1')\n", "x = int('1')\n"),
    "pickle_load": ("import pickle\npickle.load(f)\n", "import json\njson.load(f)\n"),
    "wall_clock": ("import datetime\nd = datetime.datetime.now()\n", "d = '2000-01-01'\n"),
    "unseeded_numpy_rng": ("import numpy as np\nr = np.random.default_rng()\n",
                           "import numpy as np\nr = np.random.default_rng(7)\n"),
    "legacy_global_numpy_random": ("import numpy as np\nx = np.random.rand(3)\n",
                                   "import numpy as np\nx = np.random.default_rng(1).random(3)\n"),
    "stdlib_random_unseeded": ("import random\nx = random.random()\n",
                               "import random\nrandom.seed(1)\nx = random.random()\n"),
    "unsorted_directory_listing": ("import os\nfor f in os.listdir('d'):\n    pass\n",
                                   "import os\nfor f in sorted(os.listdir('d')):\n    pass\n"),
    "absolute_user_path": ("p = '/home/someone/data.npy'\n", "p = 'data/data.npy'\n"),
    "environment_read": ("import os\nn = os.getenv('N')\n", "n = 5\n"),
    "set_iteration": ("for g in set(['a', 'b']):\n    pass\n", "for g in sorted({'a', 'b'}):\n    pass\n"),
}


class TestHazardScan(unittest.TestCase):
    def test_every_rule_has_a_firing_and_a_safe_case(self):
        self.assertEqual(set(CASES), set(tool.RULES))
        for rule, (bad, good) in CASES.items():
            self.assertIn(rule, {f["rule"] for f in tool.scan_source(bad)}, rule)
            self.assertNotIn(rule, {f["rule"] for f in tool.scan_source(good)}, rule)

    def test_numpy_allow_pickle_true_is_flagged(self):
        bad = "import numpy as np\na = np.load('x.npy', allow_pickle=True)\n"
        good = "import numpy as np\na = np.load('x.npy', allow_pickle=False)\nb = np.load('y.npy')\n"
        self.assertIn("pickle_load", {f["rule"] for f in tool.scan_source(bad)})
        self.assertFalse(tool.scan_source(good))

    def test_pathlib_glob_needs_sorting(self):
        bad = "import pathlib\nfiles = list(pathlib.Path('d').glob('*.npy'))\n"
        good = "import pathlib\nfiles = sorted(pathlib.Path('d').glob('*.npy'))\n"
        self.assertTrue(any(f["rule"] == "unsorted_directory_listing" for f in tool.scan_source(bad)))
        self.assertFalse(tool.scan_source(good))

    def test_demo_independent_of_seed(self):
        ref = tool.demo(0)["files"]
        for seed in (1, 7, 13):
            r = tool.demo(seed)
            self.assertEqual(r["files"], ref)
            self.assertEqual(r["files"]["safe"]["findings"], 0)
            self.assertEqual(r["hazardous_rules_not_triggered"], [])

    def test_line_numbers(self):
        f = tool.scan_source("x = 1\n\nimport socket\n")
        self.assertEqual(f[0]["line"], 3)


if __name__ == "__main__":
    unittest.main()
