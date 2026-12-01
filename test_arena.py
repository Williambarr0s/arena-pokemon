import json, unittest
from server import Battle, load_catalog

class ArenaTest(unittest.TestCase):
    def setUp(self): self.battle = Battle(load_catalog(), ["Bulbasaur", "Charmander", "Squirtle"], "Teste")
    def test_catalogo(self): self.assertEqual(len(load_catalog()), 10); self.assertTrue(all(len(p["golpes"]) == 4 for p in load_catalog()))
    def test_troca_perde_ataque_mas_cpu_ataca(self):
        logs, _, status = self.battle.process({"tipo":"trocar", "pokemon":2})
        self.assertEqual(logs[0]["acao"], "troca"); self.assertEqual(logs[1]["lado"], "cpu"); self.assertEqual(status, "CONTINUAR")
    def test_pocao(self):
        self.battle.player[0]["hp"] = 50
        self.battle.process({"tipo":"pocao"})
        self.assertEqual(self.battle.potions, 1)
        self.assertLessEqual(self.battle.player[0]["hp"], 85)
        self.assertGreater(self.battle.player[0]["hp"], 50)

if __name__ == "__main__": unittest.main()
