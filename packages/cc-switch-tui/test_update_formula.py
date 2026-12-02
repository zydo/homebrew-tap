import importlib.util
import unittest
from pathlib import Path
spec = importlib.util.spec_from_file_location('update_formula', Path(__file__).with_name('update_formula.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class FormulaTests(unittest.TestCase):
    def test_stable_formula_uses_immutable_assets_and_checksums(self):
        sums = '\n'.join('a' * 64 + '  ' + name for name in module.ASSETS.values())
        result = module.formula('0.1.0', sums)
        self.assertIn('releases/download/v0.1.0/', result)
        self.assertNotIn('latest/download', result)
        self.assertIn('if build.head?', result)
        self.assertNotIn('aff=', result)

    def test_requirement_is_embedded_not_loaded_from_an_installed_tap_path(self):
        sums = '\n'.join('a' * 64 + '  ' + name for name in module.ASSETS.values())
        text = module.formula('0.1.0', sums)
        requirement = Path(__file__).with_name('rust_requirement.rb').read_text()
        self.assertTrue(text.startswith(requirement))
        self.assertNotIn('require_relative', text)
        self.assertIn('depends_on CcSwitchTuiRustRequirement', text)

    def test_invalid_data_cannot_become_ruby_code(self):
        for version in ['0.1.0"; system("false")', 'latest', 'v0.1.0', '0.1.0-rc1']:
            with self.assertRaises(ValueError):
                module.formula(version, '')
        for sums in ['', 'bad  file', 'a' * 64 + '  x\n' + 'a' * 64 + '  x']:
            with self.assertRaises(ValueError):
                module.formula('0.1.0', sums)


if __name__ == '__main__':
    unittest.main()
