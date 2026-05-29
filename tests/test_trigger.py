"""Testes do USE CASE de trigger.

Rodam sem rede, sem MIDI e sem framework de I/O — exatamente o objetivo da
separação de camadas. Execute com: `python -m pytest` ou `python -m unittest`.
"""

import unittest

from osc_to_midi.trigger import TriggerKind, TriggerLogic


class TestDistanceTrigger(unittest.TestCase):
    """Modo 'distance' (invertido): ON quando dist <= 15, OFF quando dist >= 20."""

    def make(self, debounce_ms=0):
        return TriggerLogic(
            source="distance",
            enter_threshold=15.0,
            exit_threshold=20.0,
            debounce_ms=debounce_ms,
        )

    def test_dispara_note_on_abaixo_do_enter(self):
        t = self.make()
        ev = t.update(10.0, now=1.0)
        self.assertIsNotNone(ev)
        self.assertIs(ev.kind, TriggerKind.NOTE_ON)
        self.assertTrue(t.is_on)

    def test_nao_dispara_acima_do_enter(self):
        t = self.make()
        self.assertIsNone(t.update(30.0, now=1.0))
        self.assertFalse(t.is_on)

    def test_note_off_apenas_apos_exit(self):
        t = self.make()
        t.update(10.0, now=1.0)  # ON
        # Entre 15 e 20 (zona morta da histerese): permanece ON.
        self.assertIsNone(t.update(18.0, now=2.0))
        self.assertTrue(t.is_on)
        # Acima de 20: desliga.
        ev = t.update(25.0, now=3.0)
        self.assertIsNotNone(ev)
        self.assertIs(ev.kind, TriggerKind.NOTE_OFF)
        self.assertFalse(t.is_on)

    def test_sem_evento_duplicado_enquanto_ligado(self):
        t = self.make()
        t.update(10.0, now=1.0)  # ON
        self.assertIsNone(t.update(8.0, now=2.0))  # continua perto, sem novo ON

    def test_debounce_bloqueia_mudanca_rapida(self):
        t = self.make(debounce_ms=100)
        ev_on = t.update(10.0, now=1.0)  # ON em t=1.0
        self.assertIs(ev_on.kind, TriggerKind.NOTE_ON)
        # OFF pedido 50ms depois: bloqueado pelo debounce de 100ms.
        self.assertIsNone(t.update(25.0, now=1.05))
        self.assertTrue(t.is_on)
        # OFF pedido 150ms depois: permitido.
        ev_off = t.update(25.0, now=1.15)
        self.assertIs(ev_off.kind, TriggerKind.NOTE_OFF)


class TestNormalizedTrigger(unittest.TestCase):
    """Modo 'normalized' (direto): ON quando norm >= 0.30, OFF quando norm <= 0.20."""

    def make(self):
        return TriggerLogic(
            source="normalized",
            enter_threshold=0.30,
            exit_threshold=0.20,
            debounce_ms=0,
        )

    def test_on_acima_do_enter(self):
        t = self.make()
        ev = t.update(0.5, now=1.0)
        self.assertIs(ev.kind, TriggerKind.NOTE_ON)

    def test_off_abaixo_do_exit(self):
        t = self.make()
        t.update(0.5, now=1.0)
        ev = t.update(0.1, now=2.0)
        self.assertIs(ev.kind, TriggerKind.NOTE_OFF)

    def test_zona_morta_mantem_estado(self):
        t = self.make()
        t.update(0.5, now=1.0)  # ON
        self.assertIsNone(t.update(0.25, now=2.0))  # entre 0.20 e 0.30
        self.assertTrue(t.is_on)


class TestConstrucao(unittest.TestCase):
    def test_source_invalido(self):
        with self.assertRaises(ValueError):
            TriggerLogic("xpto", 1, 2, 0)


if __name__ == "__main__":
    unittest.main()
